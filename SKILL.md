---
name: devteam
description: "Use in an AI coding tool once a plan (from an interview or plan mode) is finished and it is time to build it. Splits the plan into project → phases (phase 1 to N) → tasks. Tasks get unit tests only where needed; every phase gets design approval, acceptance tests, an independent review, a code review and user confirmation; commits are made per feature. Independent phases can run in parallel worktree sessions. Use only when the user calls it directly. /devteam [plan path] [phase N|merge|status]"
argument-hint: "[plan path] [phase N|merge|status]"
disable-model-invocation: true
---

# devteam: build from a plan

Do the interview and the high-level design in the tool's normal way (conversation, plan mode). This skill only sets the rules for working after the plan exists.
If the text after the skill name (the arguments) contains a file path, that file is the plan. Read the rest as extra instructions (`phase N`: do that phase; `merge`: do the merge in "Parallel sessions" below; `status`: do only "Status report" below).
If an old argument arrives (`init`, `join`, `mgr`, `dev`, `qa`), say "This now runs in a single session" and follow the flow below.
Talk to the user, and write the plan file and reports, in the user's language.

## Environment
The text uses Claude Code feature names. In tools that lack a feature (Codex, Gemini CLI, Copilot, Cursor and others), read it as follows. The approval, commit and security rules are the same in every tool.

| In the text | If the feature is missing |
|---|---|
| `/devteam …` | The tool's own way to call a skill (for example, `$devteam …` in Codex) |
| Plan mode | Show the design in chat without changing files, then get approval |
| `/clear` | Open a new conversation |
| Explore or general-purpose subagent | The main session does the work itself |
| `devteam-reviewer` | If the tool has subagents, pass the contents of this skill's `agents/devteam-reviewer.md` as instructions. If not, the main session reviews by those instructions and writes `low independence` in the report |
| `code-review`, `/security-review` | The tool's code review feature. If there is none, review `git diff` for correctness and security yourself and say so in the report |
| `/verify` | Write out the steps for the user to run the app and check it |
| Worktree session (`claude -w`) | Open a new conversation in a folder made with `git worktree add` |
| Push-blocking hook | The method for that tool in `setup.md`. If none works, say that nothing blocks pushes and simply follow the rule not to push |
| `CLAUDE.md` | The tool's rules file (such as `AGENTS.md`) |

## Units of work
- **Project:** the whole plan. Holds the list of phases.
- **Phase (phase 1 to N):** one result the user can check, and one feature that can be reverted on its own (without this phase's commits, tests still pass up to the previous phase). It is the unit for design approval, acceptance tests, review and `/clear`. Commits are per feature, so a phase with several features has several commits.
- **Task:** one behaviour. Confirmed by tests and changes only a few files. Runs without approval.
- For small work with a single phase, skip the phase list in step 2 and run it as phase 1. Handle a trivial fix (one file, only one interpretation, no effect on security or UI) as one task with no plan file, and do only items 1, 2 and 5 of step 5 (skip the code review). Give the reviewer the original request.

## Flow
1. **Setup.** The first time in a project, read and follow `setup.md` (push-blocking hook, no reading of secret files, review subagent).
2. **Plan file (project).** Keep the plan as one file in the project. The review subagent and new sessions cannot see the conversation, and a compacted conversation leaves only a summary.
   - Look in this order: the path given as an argument → the final plan in the conversation → an existing `PLAN.md`, `SPEC.md` or `devteam/SPEC.md`
   - Copy a plan from the conversation into `PLAN.md` at the project root as it is, without rewriting it, and put `## Decision log` at the very end.
   - If there is no phase list, split the plan into phases 1 to N and propose one line each for the goal, the completion criteria (acceptance criteria), the files to change and whether it is `parallel: yes` (see the conditions in "Parallel sessions"). Append the list once approved. Make each phase one feature that can be reverted on its own. If a phase mixes a new feature with a fix for an existing bug, split it. Even when the user approves grouping several small features into one phase, commit each feature separately.
   - If a plan file exists and the conversation holds a new plan, ask whether to append or replace. Also ask when it is unclear which plan is final.
   - If there is no plan, start with the interview and design in the normal way and continue once the user approves. Do not change code before approval.
3. **Phase design → approval.** At the start of a phase, present the task list and the acceptance test scenarios and get approval (in chat or plan mode). Append what was approved to the plan file as `## Phase N`.
   - Before starting, check for uncommitted changes with `git status` and report any.
   - Before starting, take the machine's CPU and RAM into account. If free memory is short (at least 1 GB is needed), split the work into smaller pieces (one heavy command at a time, tests per file or folder). Example check on Windows: `(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory` (KB).
   - If the phase handles external input (files, uploads, network, user text), authentication or permissions, external commands, file paths or secrets, put the security cases in the tests (bad input, oversized input, path traversal, injection, unauthorised requests and so on).
   - If the phase collects or stores personal data, or starts using a new external API or library, write one line in `## Phase N` on what is collected, stored and logged, and on the terms of use and licence. Check licences in the package metadata. Write `not verified` for terms you could not check, and tell the user.
   - Write the acceptance tests first (failing is normal at this point). For anything that cannot be automated, write the steps for the user to check.
4. **Repeat tasks.** The main session does this itself. For a task with branches, boundaries, parsing, security or money calculations: write the unit test → see it fail → implement → see it pass (including existing tests). For other simple tasks, implement and run only the existing tests (the phase's acceptance tests are the safety net). When a task is finished, write `[done] command run · result` on it.
   - Do not make tests pass by deleting them, disabling them or changing expected values. If you think a test is wrong, stop and ask.
   - If the same fix fails twice, write the cause and the attempts in the decision log and suggest starting again after `/clear`.
5. **Finish the phase.**
   1. Run the full test suite and the acceptance tests. If the full suite takes too long, run every test in the area of the changed files instead, and say so in the report.
   2. Give `devteam-reviewer` the plan file path, the list of changed files (`git status --porcelain -uall`) and the changes (`git diff`). Without git, write out the changed files and their contents. Fix only findings that affect correctness or security.
   3. Code review: run the `code-review` skill at `medium` (use `high` for a phase that put security cases in its tests in step 3, or that deals with concurrency, processes, money or parsers). Do not use the automatic fix option.
      - Correctness findings: write a test that reproduces it → see it fail → fix → see it pass.
      - Other findings (simplification, reuse, efficiency): apply them if they are within this phase, otherwise write them under `Out-of-scope notes`.
      - Write findings you do not apply in the decision log as `finding · not applied · reason`.
      - If a fix changed behaviour, run item 1 again (skip this if only comments or wording changed). If it changed the design, do item 2 again too.
   4. If there is an app to run and look at (UI or server), tell the user to enter `/verify`.
   5. Report → user confirms → commit (one per feature, documents separately; see "Commits and security"). Before committing, check once whether any added comment, test description, document or commit message contains plan numbers (`AT7-1`, `(S7)`, `phase N` and so on), and replace them with what they mean.
   6. Write `[done]` and `Next: phase N+1` under `## Phase N` in the plan file, and tell the user: "Enter `/clear`, then `/devteam` to start the next phase."
6. **Finish the project.** After the last phase, run all acceptance tests and the full test suite once more and give the final report.
   - Security review: if `git rev-parse --verify --quiet refs/remotes/origin/HEAD` succeeds (there is a remote), run `/security-review`, report the result, and fix findings in the normal flow (fix → test → user confirms → commit). That skill only looks at committed changes compared with the remote, so do it once here, before the push. If there is no remote, write in the report: "No remote: covered by the reviewer's security check in each phase."

- When `/devteam` is started again, read `[done]`, `Next:` and the decision log in the plan file first, then continue. In a parallel session, also read `progress-phase-N.md`.

## Parallel sessions (optional)
- Split only independent phases into separate sessions. A phase is independent when: the files to change do not overlap; it does not change shared files (dependencies, lock files, routing, DB schema, common settings); it does not use another phase's result; ports and test databases do not overlap. Two at a time is the recommended limit.
- Start each session in a worktree (desktop: turn on Worktree before starting; CLI: `claude -w <name>`). Do not work in the original folder from two sessions.
- Input: `/devteam <absolute path of the plan in the original folder> phase N`. Uncommitted files are not in the worktree, so only read the plan in the original folder.
- Check at the start: was this phase approved as `parallel: yes`, and are the earlier phases' commits on this branch (`git log --oneline`)? If not, stop and say so (if earlier commits are missing: the user pushes, or turns on the setting `worktree.baseRef: "head"`, and opens a new session). Install dependencies again in the worktree.
- Records: write what steps 3 to 5 would put in the plan file (`## Phase N`, `[done]`, decision log) in `progress-phase-N.md` at the worktree root. Replace item 6 of step 5 with: "Committed. Enter `/devteam merge` in the session of the original folder."
- ⚠️ Do not archive or delete that session before the merge. Its branch may be deleted together with the worktree.
- `/devteam merge` (session in the original folder): show the branches to merge with `git worktree list`, get approval and merge them locally one at a time (this is not a push). If there is a conflict, stop and ask. Then run the full test suite and the acceptance tests, move the contents of each `progress-phase-N.md` into `## Phase N` in the plan file (delete the copies that came in with the merge), update `Next:` → report → user confirms → commit. The user cleans up the worktrees.

## Questions
- If there are two or more interpretations and they change the scope, behaviour, data, UI or security, stop and ask. Do not fill in with guesses what is not in the plan, the decision log or the repository.
- First look up anything the repository can answer. Ask with 2 to 4 choices and put the recommended one first.
- If the project's existing rules (`CLAUDE.md` and so on) differ from this skill, ask about each item.
- Only the main session asks the user. Subagents cannot ask, so include in their instructions: "If something is ambiguous, do not guess; return `Question: choices`."
- Write each decision in the plan file's decision log right away as `date · decision · reason`.

## Subagents
- The main session does the development, unit tests and acceptance tests. Use subagents only for:
  - Broad searches (Explore). Test runs with very long output (a general-purpose subagent runs them and returns only a summary of failures).
  - Tasks processed in parallel whose files are clearly separate. Trust the result only after reading the diff and running the tests again.
  - The independent review at the end of a phase (`devteam-reviewer`).
- Pass along: the goal, the plan file path, the files it may change, the result format and the question rule above.

## Commits and security
- Commit only after the user has checked the result and clearly approved the commit (for example, "confirmed").
- **The unit is one feature (one logical change).** You should be able to write the commit message as one sentence without "and". A trivial fix is one commit by itself.
  - If a phase has two or more features (design numbers or groups of tasks), commit each one (only a phase with a single feature has a single commit).
  - Do not mix bug fixes, refactoring, settings or documents (the plan's `[done]` marks and records) with feature commits; commit them separately. Put a test in the commit of the feature it checks.
  - Put fixes for review findings in the feature's commit if it has not been committed yet, otherwise in a separate commit.
- Tests must pass at every commit (the build and tests work with only the commits up to that point).
- Do not commit only part of a file (no `git add -p`). So if two features change the same file, say so during the design in step 3, set their order, and take the first feature through items 1 to 5 of step 5, including the commit, before changing the next one.
- Do not run several phases in a row without committing. While waiting for the user's confirmation, start the next phase only if its files do not overlap with the previous one; if they do, stop and say so. Put several features in one commit only when the user clearly says to.
- Add changed files by name (no `git add -A` or `git add .`).
- In a shared repository, ask at the beginning whether to commit the plan file. `progress-phase-N.md` follows the same choice.
- Only the user pushes (the hook blocks it).
- Do not open `.env`, password or token files. Do not use commands that print remote URLs, such as `git remote -v`. If you see a token, do not copy its value; report only "exposed".

## Reports
- Report at the end of each phase and of the project. Include what was done, the checks that were run and their results, checks that could not be run (`not run + reason`) and open questions. Say so when you do not know, and mark estimates as `estimate`.
- Do not do work that was not requested; leave one line under `Out-of-scope notes`.
- If the ponytail plugin is on, follow it for code size. This skill's order of questions and approvals still comes first.

## Status report
- When the user asks about progress ("status report", "how far along are we?") or enters `/devteam status`, do not change files or run tests. Answer by reading only the plan file (`[done]`, `Next:`, decision log), `progress-phase-N.md` if there are parallel sessions, `git status` and `git log --oneline -5`.
- Start with one line on the current position, then the legend and three sections. If the user has their own answer format, fit this into it.
  - Legend: ✅ done · ▶️ in progress · 🔜 remaining (add a note if user input is needed) · ⏭️ skipped (dropped by decision)
  - 1) Whole project: one line per phase. Add the decision number to skipped ones.
  - 2) Flow: only the current (or next) phase, one line per step of this skill's flow (or the project's own order if its rules differ).
  - 3) Current work: what this session did, what remains, the latest commit hash.
- List anything that needs the user's input at the end as well. Write `not verified` for anything not in the records. Use status emoji only in this report.
