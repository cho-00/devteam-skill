#!/usr/bin/env python3
"""devteam hook: git push 차단(push는 사용자가 직접 한다).

.claude/settings.local.json 의 PreToolUse(Bash|PowerShell)에서 호출한다.
예전 devteam이 등록한 다른 이벤트(UserPromptSubmit·SessionStart·Edit 등)는 아무것도 하지 않고 통과시킨다.
확인: python -I devteam_hook.py --selftest
"""
import json
import re
import sys

PUSH_RE = re.compile(r"\bgit\b(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+push\b")  # git -C <경로> push 같은 옵션도 잡음
# heredoc·here-string 본문은 실행 명령이 아니라 글자이므로 검사에서 뺀다(문서 본문에 "git push"라고 쓴 것 오탐 방지).
# ponytail: `bash <<EOF` 안의 git push처럼 본문을 실행하는 우회는 못 막음. 필요하면 본문도 검사하는 쪽으로 되돌림
TEXT_RE = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$|@'.*?^'@|@\".*?^\"@", re.S | re.M)


def deny_reason(event):
    """막아야 하면 이유를, 아니면 None을 돌려준다."""
    if event.get("hook_event_name") != "PreToolUse" or event.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    cmd = TEXT_RE.sub(" ", (event.get("tool_input") or {}).get("command", ""))
    return "git push 금지 (push는 사용자가 직접)" if PUSH_RE.search(cmd) else None


def selftest():
    def r(cmd, tool="Bash", kind="PreToolUse"):
        return deny_reason({"hook_event_name": kind, "tool_name": tool, "tool_input": {"command": cmd}})

    assert r("git push")
    assert r("git -C . push origin main")
    assert r("cd x && git push --force")
    assert r("git push", tool="PowerShell")
    assert r("git status && git log --oneline -3") is None
    assert r("git commit -m x") is None
    assert r("cat > card.md <<'EOF'\npush는 사용자만: git push 금지\nEOF\necho ok") is None
    assert r("python -I - << 'PY'\ns = 'git push'\nPY") is None
    assert r("$t = @'\ngit push\n'@\nSet-Content a.md $t", tool="PowerShell") is None
    assert r("cat <<EOF > a\ntext\nEOF\ngit push")                                  # heredoc 뒤 실제 push
    assert r("git push", kind="UserPromptSubmit") is None                            # 예전 등록 이벤트는 통과
    assert deny_reason({"hook_event_name": "PreToolUse", "tool_name": "Edit", "tool_input": {}}) is None
    print("selftest ok")


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        reason = deny_reason(json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}"))
    except Exception as e:  # ponytail: hook 오류로 작업이 멈추지 않게 통과시킴(그 순간엔 차단 안 됨). 오류는 stderr에 남김
        print(f"devteam hook 오류: {e}", file=sys.stderr)
        return
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"[devteam] {reason}",
        }}, ensure_ascii=False))


if __name__ == "__main__":
    main()
