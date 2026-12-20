# Setup (once per project)

Sections 1 and 2 are for Claude Code. In any other tool, follow only section 3.

Claude Code asks for permission before writing files under `.claude/`, `~/.claude/agents/` and `.git/info/exclude`. Say in one line what you are writing and why, and get approval. If it is refused, do not work around it; note it in the report.

## 1. `.claude/settings.local.json`
- If the file already exists, do not overwrite it; merge in only the items below (append to lists). Do not put comments in the JSON.
- `<HOOK>`: the absolute path, with forward slashes (`/`), of `hooks/devteam_hook.py` in this skill's folder (base directory). If `python` does not work, use `python3`.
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
- Hook entries added by an older devteam (UserPromptSubmit, SessionStart, Edit and Write matchers) may stay. The current hook only blocks pushes and does nothing for other events.
- Check: `python -I "<HOOK>" --selftest` → `selftest ok`
- In a git repository, add `.claude/settings.local.json` and `.claude/worktrees/` (parallel session folders) to `.git/info/exclude`.

## 2. Review subagent (once per computer)
- If `~/.claude/agents/devteam-reviewer.md` is missing or differs from this skill's `agents/devteam-reviewer.md`, copy it there.
- If it cannot be copied, give a general-purpose subagent the same instructions plus "do not modify files" at review time.

## 3. Tools other than Claude Code
- The files below are user settings, so they **apply to every project**. Say so and get approval before writing. If a file already exists, do not overwrite it; only add the entry.
- They block commands that start with `git push`. They may miss a command with options first, such as `git -C <path> push`, so keep following the rule not to push.
- Reading secret files such as `.env` is not blocked by settings here; follow the rule.

Codex: `~/.codex/rules/default.rules`
```
prefix_rule(
    pattern = ["git", "push"],
    decision = "forbidden",
    justification = "Only the user pushes",
)
```
Check: `codex execpolicy check --pretty --rules ~/.codex/rules/default.rules -- git push`

Gemini CLI: `~/.gemini/policies/devteam.toml`
```toml
[[rule]]
toolName = "run_shell_command"
commandPrefix = "git push"
decision = "deny"
priority = 100
denyMessage = "Only the user pushes"
```

Antigravity CLI: `~/.gemini/antigravity-cli/settings.json`
```json
{
  "permissions": {
    "deny": ["command(git push)", "command(regex:git push( .*)?)"]
  }
}
```
The first rule is for macOS and Linux, the second for Windows shells. On Windows, a push chained after another command (`cd x && git push`) may not be blocked.

Other tools: no confirmed way to block pushes. Say that nothing blocks them and simply follow the rule.
