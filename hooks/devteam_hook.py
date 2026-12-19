#!/usr/bin/env python3
"""devteam hook: blocks git push (only the user pushes).

Called from PreToolUse (Bash|PowerShell) in .claude/settings.local.json.
Other events registered by an older devteam (UserPromptSubmit, SessionStart, Edit and so on) pass through untouched.
Check: python -I devteam_hook.py --selftest
"""
import json
import re
import sys

PUSH_RE = re.compile(r"\bgit\b(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+push\b")  # also catches options, as in git -C <path> push
# heredoc and here-string bodies are text, not commands, so they are skipped (avoids false hits on documents that mention "git push").
# ponytail: does not stop bodies that are executed, such as git push inside `bash <<EOF`. Check the bodies too if that matters
TEXT_RE = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$|@'.*?^'@|@\".*?^\"@", re.S | re.M)


def deny_reason(event):
    """Return the reason if the command must be blocked, otherwise None."""
    if event.get("hook_event_name") != "PreToolUse" or event.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    cmd = TEXT_RE.sub(" ", (event.get("tool_input") or {}).get("command", ""))
    return "git push is not allowed (only the user pushes)" if PUSH_RE.search(cmd) else None


def selftest():
    def r(cmd, tool="Bash", kind="PreToolUse"):
        return deny_reason({"hook_event_name": kind, "tool_name": tool, "tool_input": {"command": cmd}})

    assert r("git push")
    assert r("git -C . push origin main")
    assert r("cd x && git push --force")
    assert r("git push", tool="PowerShell")
    assert r("git status && git log --oneline -3") is None
    assert r("git commit -m x") is None
    assert r("cat > card.md <<'EOF'\nonly the user pushes: no git push\nEOF\necho ok") is None
    assert r("python -I - << 'PY'\ns = 'git push'\nPY") is None
    assert r("$t = @'\ngit push\n'@\nSet-Content a.md $t", tool="PowerShell") is None
    assert r("cat <<EOF > a\ntext\nEOF\ngit push")                                  # real push after a heredoc
    assert r("git push", kind="UserPromptSubmit") is None                            # old registered events pass
    assert deny_reason({"hook_event_name": "PreToolUse", "tool_name": "Edit", "tool_input": {}}) is None
    print("selftest ok")


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        reason = deny_reason(json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}"))
    except Exception as e:  # ponytail: let the command through so a hook error does not stop work (nothing is blocked then). The error goes to stderr
        print(f"devteam hook error: {e}", file=sys.stderr)
        return
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"[devteam] {reason}",
        }}, ensure_ascii=False))


if __name__ == "__main__":
    main()
