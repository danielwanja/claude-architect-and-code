# Appendix C. Starter Templates

These files are the smallest useful Claude Code setup for any repo. Replace the placeholders in angle brackets and commit the result through a reviewed pull request (Chapter 12). Acme's filled-in versions are in the companion repo at tag `ch12`.

## CLAUDE.md

Save it at the repo root. Keep only lines that pass the two-question test: Claude couldn't learn it from the code, or wouldn't go and look (Chapter 3).

```markdown
## Commands
- Install: <install command>
- Build: <build command>
- Test: <test command>
- One test file: <one test file command> <file>
- Typecheck: <typecheck command>
- Lint: <lint command>

## Rules
- <decision the code doesn't show, and why>
- <where a kind of logic lives; never re-implement it elsewhere>

## House libraries
- <job>: <library>. Never hand-write <what it owns>.

## Gotchas
- <generated or misleading file>, and what to do instead.
```

Rules for one area go in `.claude/rules/` with a `paths:` filter.

## Permissions and the sandbox

Save it as `.claude/settings.json`. Allow the inner loop, ask before anything leaves the machine or adds code, and deny secrets and deploys (Chapter 5). Settings files are strict JSON: no comments, no trailing commas.

```json
{
  "permissions": {
    "allow": [
      "Bash(<test command> *)", "Bash(<typecheck command>)",
      "Bash(<lint command>)", "Bash(git status *)",
      "Bash(git diff *)", "Bash(git commit *)"
    ],
    "ask": ["Bash(git push *)", "Bash(<install command> *)", "mcp__<server>"],
    "deny": [
      "Read(./.env)", "Read(./.env.*)", "Read(./<secret file>)",
      "Bash(<deploy command> *)", "mcp__<server>__<deploy tool>"
    ]
  },
  "sandbox": { "enabled": true, "failIfUnavailable": true }
}
```

`failIfUnavailable` stops Claude Code from starting where the sandbox can't run, such as native Windows (Chapter 5). MCP rules use the key you gave the server. For the Firebase server added as `firebase`, the deploy rule is `mcp__firebase__firebase_deploy`. Personal additions go in `.claude/settings.local.json`.

## Hooks: a Stop gate and a file guard

Add this `hooks` key to the same `.claude/settings.json`. The `Stop` hook sends Claude back to work until your fastest check passes (Chapter 4). The `PreToolUse` hook runs the guard script below before every edit, and `onFailure` blocks the edit if the script itself fails (Chapter 5).

```json
{
  "hooks": {
    "Stop": [{
      "hooks": [
        { "type": "command", "command": "<fast test> --silent 1>&2 || exit 2" }
      ]
    }],
    "PreToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/protect-files.sh",
        "onFailure": "block"
      }]
    }]
  }
}
```

Save the guard as `.claude/hooks/protect-files.sh` and run `chmod +x` on it. It needs `jq` on every machine. Exit code 2 blocks the edit and sends the message to Claude.

```bash
#!/bin/bash
FILE_PATH=$(jq -r '.tool_input.file_path // empty')
PROTECTED=(".env" "<secret file>" "<lock file>" ".git/")
for pattern in "${PROTECTED[@]}"; do
  if [[ "$FILE_PATH" == *"$pattern"* ]]; then
    echo "Blocked: $FILE_PATH matches '$pattern'" >&2
    exit 2
  fi
done
exit 0
```

## A read-only reviewer subagent

Save it as `.claude/agents/reviewer.md`. With only `Read`, `Grep` and `Glob`, it can't edit anything, and Claude Code enforces that (Chapter 11). Ask for it by name: "have the reviewer check this branch against `<spec file>`."

```markdown
---
name: reviewer
description: Checks a branch against its spec. Use before opening a PR.
tools: Read, Grep, Glob
---
You review code you didn't write. Compare the changed files with the
spec you're given and <checklist file>: is each requirement built, and
does each listed edge case have a test? Report only correctness gaps,
with file:line and evidence. Skip style.
```

## A Skill

Save it as `.claude/skills/<skill-name>/SKILL.md` and run it as `/<skill-name> <arguments>`. Claude Code puts your arguments where `$ARGUMENTS` appears (Chapter 3). Keep the `disable-model-invocation` line only for a Skill with side effects, so that only you can start it.

```markdown
---
name: <skill-name>
description: <What it does and when to use it, in one sentence.>
disable-model-invocation: true
---
Do this for: $ARGUMENTS
1. Read <example file> and its tests for patterns.
2. <Step>.
3. Run <typecheck command> and <test command>. Paste the output.
```

To make it test-first, put the test step before the code and add "run them and confirm they fail."

