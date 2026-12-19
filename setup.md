# 준비 (프로젝트에서 처음 한 번)

1·2절은 Claude Code용이다. 다른 도구면 3절만 따른다.

`.claude/` 아래 파일, `~/.claude/agents/`, `.git/info/exclude`는 쓰기 전에 Claude Code가 권한을 묻는다. 무엇을 왜 쓰는지 한 줄로 알리고 승인을 받는다. 거부되면 우회하지 말고 보고에 남긴다.

## 1. `.claude/settings.local.json`
- 파일이 이미 있으면 덮어쓰지 말고 아래 항목만 합친다(목록은 이어 붙인다). JSON에 주석을 넣지 않는다.
- `<HOOK>` 자리: 이 스킬 폴더(Base directory) 안 `hooks/devteam_hook.py`의 절대 경로를 슬래시(`/`)로 쓴다. `python`이 안 되면 `python3`를 쓴다.
```json
{
  "permissions": {"deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)"]},
  "hooks": {
    "PreToolUse": [
      {"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": "python -I \"<HOOK>\""}]}
    ]
  }
}
```
- 예전 devteam이 넣은 hook 등록(UserPromptSubmit·SessionStart, Edit·Write matcher)은 남아 있어도 된다. 지금 hook은 push 차단만 하고 나머지 이벤트에는 아무것도 하지 않는다.
- 확인: `python -I "<HOOK>" --selftest` → `selftest ok`
- git 저장소면 `.git/info/exclude`에 `.claude/settings.local.json`과 `.claude/worktrees/`(병렬 세션 폴더)를 넣는다.

## 2. 검토 서브에이전트 (PC마다 한 번)
- `~/.claude/agents/devteam-reviewer.md`가 없거나 이 스킬의 `agents/devteam-reviewer.md`와 내용이 다르면 그 위치에 복사한다.
- 복사할 수 없으면 검토 때 범용 서브에이전트에 같은 지시와 "파일 수정 금지"를 넘긴다.

## 3. Claude Code가 아닌 도구
- 아래 파일은 사용자 설정이라 **모든 프로젝트에 적용된다.** 쓰기 전에 그 점을 알리고 승인을 받는다. 파일이 이미 있으면 덮어쓰지 말고 항목만 더한다.
- 둘 다 `git push`로 시작하는 명령을 막는다. `git -C <경로> push`처럼 옵션이 앞에 오면 막지 못할 수 있으므로, push하지 않는다는 규칙은 그대로 지킨다.
- `.env` 같은 비밀 파일 읽기 금지는 설정으로 막지 않고 규칙으로 지킨다.

Codex: `~/.codex/rules/default.rules`
```
prefix_rule(
    pattern = ["git", "push"],
    decision = "forbidden",
    justification = "push는 사용자가 직접 한다",
)
```
확인: `codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- git push`

Gemini CLI: `~/.gemini/policies/devteam.toml`
```toml
[[rule]]
toolName = "run_shell_command"
commandPrefix = "git push"
decision = "deny"
priority = 100
denyMessage = "push는 사용자가 직접 한다"
```

그 밖의 도구: 확인된 차단 방법이 없다. 차단 장치가 없다고 알리고 규칙으로만 지킨다.
