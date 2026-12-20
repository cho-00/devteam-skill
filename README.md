# devteam

An AI coding skill that takes a finished plan and builds it all the way through.
## Why I made it

When you hand an AI a large job in one go, it is hard to tell how far it has got, and hard to undo when unwanted changes slip in.
So this skill splits the work into pieces that can be reverted and has a person check at each important point.

## Flow

1. Split the plan into **phases (1 to N)**. Each phase is one feature that can be reverted on its own.
2. For each phase, present the design and the acceptance test scenarios first and get **approval**.
3. Implement and test in small tasks.
4. Look for defects with a **review subagent** that did not write the code, plus a code review.
5. Once the user has checked and approved the result, commit it feature by feature.

## Safeguards

- Only a person pushes. In Claude Code, a hook blocks `git push`.
- Tests are never deleted or given new expected values just to make them pass.
- `.env` and token files are never opened.
- When something can be read in more than one way, it asks with choices instead of guessing.

## Usage

| Input | What it does |
|---|---|
| `/devteam PLAN.md` | Split the plan into phases and start |
| `/devteam PLAN.md phase 2` | Do phase 2 |
| `/devteam status` | Report how far the work has got |
| `/devteam merge` | Merge phases that were done in parallel |

It replies in the language you use.

## Installation (Windows PowerShell)

Claude Code:

```powershell
git clone https://github.com/cho-00/devteam-skill.git "$HOME\.claude\skills\devteam"
```

Codex, Antigravity CLI, Gemini CLI and VS Code Copilot (shared folder):

```powershell
git clone https://github.com/cho-00/devteam-skill.git "$HOME\.agents\skills\devteam"
```

The folder must be named `devteam`. Some tools cannot load a skill whose folder name differs from its skill name.

Push blocking works only after you register it once, as described in [setup.md](setup.md). The Claude Code hook needs Python 3.

## Using it with other AI tools

It follows [Agent Skills](https://agentskills.io/specification) (`SKILL.md`), an open format shared by several tools.

| Tool | How to call it |
|---|---|
| Claude Code, VS Code Copilot | `/devteam` |
| Codex | `$devteam` |
| Antigravity CLI | `/devteam` |
| Gemini CLI | Say "use the devteam skill". Replaced by Antigravity CLI for unpaid and Google One users |

For features that differ between tools, such as plan mode and subagents, the "Environment" table in [SKILL.md](SKILL.md) says what to do instead.

I use it with Claude. For the other tools I followed their official documentation but have not run it there myself.

## Files

| File | Contents |
|---|---|
| [SKILL.md](SKILL.md) | Working rules |
| [setup.md](setup.md) | One-time setup |
| [agents/devteam-reviewer.md](agents/devteam-reviewer.md) | Read-only review subagent |
| [agents/openai.yaml](agents/openai.yaml) | Codex setting (run only when called directly) |
| [hooks/devteam_hook.py](hooks/devteam_hook.py) | Push-blocking hook for Claude Code. Check it with `--selftest` |
