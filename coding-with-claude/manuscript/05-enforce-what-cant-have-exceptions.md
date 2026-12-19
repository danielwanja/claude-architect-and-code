# Chapter 5. Enforce What Can't Have Exceptions

*Most of the time you want Claude to decide. For the few rules that can't bend, make Claude Code enforce them. This chapter turns them into committed permission rules, hooks and a sandbox, and tunes auto mode so it stops getting in the way.*

**You'll set up:** a committed `.claude/settings.json` with allow, ask and deny rules, a `PreToolUse` protect-files hook, the sandbox, and user-level auto-mode settings that describe your trusted setup.

A small game studio kept one line in capitals in its `CLAUDE.md`: never edit the generated save-format code. Claude honored it for months. Then, deep in a long refactor, it found the generated file out of step with the schema and patched the file instead of the schema. A beta build shipped that couldn't load older saves.

Nobody added more capitals. A developer asked Claude for a hook that blocks edits to the generated folder, and deleted the line. Claude no longer keeps that rule; Claude Code does.

## Know which instructions Claude decides and which Claude Code enforces

Every instruction is one of two kinds. Some you write and Claude reads, such as your prompt, `CLAUDE.md` or a Skill; Claude usually follows them, but it decides. Others you configure, such as a hook, a deny rule or a managed setting, and Claude Code applies them every time. Anthropic's [best-practices guide](https://code.claude.com/docs/en/best-practices) shows most controls in both kinds:

| | Claude decides | Claude Code enforces |
| --- | --- | --- |
| What to do | Prompt, `CLAUDE.md`, Skills Claude picks | Hooks; Skills only you can start |
| What it can touch | Auto mode's classifier | Deny rules, strict sandbox, managed settings |
| When it's done | Evidence you ask for, `/goal`, `/code-review` | Tests, a `Stop` hook, CI |
| How much it spends | Effort, Claude's own pace | Turn and budget caps on `-p`, a spend limit |
| Who has the last word | Claude's summary | Branch protection, the person who merges |

Most of the time, you want Claude to decide. Almost every guideline has exceptions, and with the code in front of it, Claude usually judges them better than a rule written in advance. Enforcement is for the few project-specific things that must always or never happen.

The guide's test cuts both ways. If you keep adding emphasis to a `CLAUDE.md` line and Claude still misses it, the line belongs in a hook. If a hook encodes only a preference, delete it. Use this prompt when you're choosing what to enforce:

```text
# Prompt
Read CLAUDE.md and every file in .claude/rules/. Sort each line into
guidelines Claude should weigh and rules with zero exceptions. For
each rule, say whether a deny rule, a hook or a managed setting should
enforce it, and why. Don't change any file.
```

**In your repo:** run that prompt on your own `CLAUDE.md`, and pick at most three lines to enforce.

## Write the team's permission rules

Modes are personal; Chapter 1 lists them. Rules are the team's, so put them in `.claude/settings.json` and commit it. Here is Acme's:

```json
{
  "permissions": {
    "allow": [
      "Bash(npm test *)", "Bash(npm run typecheck)", "Bash(npm run lint)",
      "Bash(npm run test:emu)", "Bash(npm run test:e2e)",
      "Bash(git status *)", "Bash(git diff *)", "Bash(git commit *)"
    ],
    "ask": ["Bash(git push *)", "Bash(npm install *)", "mcp__firebase"],
    "deny": [
      "Read(./.env)", "Read(./.env.*)", "Read(./apps/api/.secret.local)",
      "Bash(firebase deploy *)", "mcp__firebase__firebase_deploy"
    ]
  }
}
```

Allow the boring inner loop. Ask before anything leaves the machine or pulls in new code. Deny secrets and deploys, because Acme deploys from CI, never from a session.

The ask on push matters more than it looks: auto mode allows pushes to any branch, including the default branch. An ask rule such as `Bash(git push *)` prompts even in auto mode, though it can miss variants like `git -C <dir> push`.

The Firebase MCP server from Chapter 3 can deploy too, and deploys stay a human decision. MCP rules name `mcp__<server>` for all of a server's tools, or `mcp__<server>__<tool>` for one. So every Firebase tool asks first, and the deploy tool is denied outright. The name `mcp__firebase__firebase_deploy` assumes you added the server under the key `firebase`, as Chapter 3 did. Run `/mcp` to see your version's tools.

Use this prompt to start the file for your own repo:

```text
# Prompt
Read package.json and the scripts it calls. Propose a
.claude/settings.json: allow the commands I run on every change, ask
before anything that pushes, installs or deploys, and deny reads of
the .env files and apps/api/.secret.local. Show me the file; don't
write it.
```

A few rules of evaluation are worth memorizing:

- **Deny, then ask, then allow.** The first match wins, so an allow can't carve an exception out of a deny.
- **Lists merge** across user, project and local files. If any level denies a tool, no other level can allow it.
- **Use `Edit(...)` for path rules.** `Write(...)` rules never match. Chapter 4 locks tests this way.
- **Trust comes first.** In a fresh clone, project allow rules wait until you accept the folder-trust dialog. Deny rules apply at once.

Run `/permissions` to see every rule and its file. "Yes, and don't ask again" saves an allow rule to `.claude/settings.local.json`, which grows quietly; review it now and then.

### Choose who each rule binds, and keep the set small

Where a rule lives decides who it binds. The best-practices guide sorts the files into three scopes:

- **Just you.** `~/.claude/settings.json` covers all your projects, and `.claude/settings.local.json` covers you in this repo.
- **Everyone in the repo.** `.claude/settings.json` and its hooks apply to every teammate once committed. Deny rules apply at once; allow rules and hooks wait for each person's workspace trust.
- **The whole organization.** Managed settings come from the admin console, device management or a `managed-settings.json` file. No personal or project file can override them, so a security team's policy belongs there.

Whatever the scope, keep the enforced set small. Every hook and deny rule sometimes fires when it shouldn't, and someone maintains each one. If you have dozens, most are preferences Claude could weigh itself.

**In your repo:** open `.claude/settings.local.json`, move the rules your whole team needs into the committed file, and delete the rest.

## Turn non-negotiables into hooks

A hook runs something of yours at a fixed point in Claude's loop, such as before a tool call or when Claude tries to stop. It can be:

- a shell command, the usual case;
- a POST to an HTTP endpoint;
- a tool on one of your MCP servers;
- a `prompt` or `agent` hook, which asks a model to decide.

Only `command` and `http` hooks enforce; the model-based kinds are still a judgment. If a hook must not fail open, add `"onFailure": "block"`. Then the action stops when the hook itself crashes, times out or can't start. For a commit secret scanner, you'd rather block the commit than let it through unscanned.

Acme blocks edits to secrets, the lockfile and git internals with a `PreToolUse` hook. The script is `.claude/hooks/protect-files.sh`, made executable with `chmod +x`:

```bash
#!/bin/bash
FILE_PATH=$(jq -r '.tool_input.file_path // empty')
PROTECTED_PATTERNS=(".env" ".secret.local" "package-lock.json" ".git/")
for pattern in "${PROTECTED_PATTERNS[@]}"; do
  if [[ "$FILE_PATH" == *"$pattern"* ]]; then
    echo "Blocked: $FILE_PATH matches protected pattern '$pattern'" >&2
    exit 2
  fi
done
exit 0
```

Exit code 2 blocks the action and sends the stderr message to Claude. Exit 0 approves nothing; the normal permission flow still applies. Register the hook in the `hooks` object of `.claude/settings.json`, beside Chapter 4's `Stop` hook:

```json
"PreToolUse": [{
  "matcher": "Edit|Write",
  "hooks": [{
    "type": "command",
    "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/protect-files.sh",
    "onFailure": "block"
  }]
}]
```

With `onFailure`, a script that won't start blocks edits instead of allowing them. The hook watches only the edit tools, so `npm install` still updates the lockfile.

### Ask Claude to write the hook

You don't have to write hooks by hand. Describe a rule with zero exceptions, and Claude writes the script and the registration. Acme's `openapi.yaml`, which Chapter 8 generates from the Zod schemas, is a typical case:

```text
# Prompt
Write a PreToolUse hook that blocks edits to packages/shared/openapi.yaml.
It's generated from the Zod schemas, so the message should tell Claude
to change the schema and run the generator instead. Register it in
.claude/settings.json with onFailure set to block. Show me both before
you save them.
```

Then check it with `/hooks`. "Prefer named exports" has exceptions, so it stays in `CLAUDE.md`. Two more hooks earn their place on most teams: a `PostToolUse` formatter (it can't block; the edit already happened) and Chapter 4's `Stop` gate.

Hooks run outside the sandbox with your full user access, so review them like production code. The [hooks guide](https://code.claude.com/docs/en/hooks-guide) lists every event and input field.

**In your repo:** pick the one file or folder that must never be hand-edited, and have Claude write the hook for it.

## Put a wall around the shell

Deny rules hold in every mode, but they match tool calls, not intent. A `Read(./.env)` deny blocks the Read tool and common commands such as `cat .env`, but not a script that opens the file itself. A `WebFetch` deny does nothing about `curl` to the same domain. Rules shape what Claude tries; the sandbox decides what a command can do.

The sandbox is an operating-system boundary around Claude's shell commands and their child processes, on macOS, Linux and WSL2. On native Windows, commands run unsandboxed. It's off by default. Turn it on with `/sandbox`, which saves your choice locally, or commit it for the team:

```json
{
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false
  }
}
```

- **`failIfUnavailable`** makes Claude Code exit at startup instead of quietly running commands unsandboxed. On native Windows it won't start at all, so commit it only if your team uses macOS, Linux or WSL2.
- **`allowUnsandboxedCommands: false`** is strict mode (the Overrides tab in `/sandbox`). By default Claude can ask to retry a blocked command outside the sandbox; strict mode removes that door.

Sandboxed writes stay in the project, a temp directory and added directories, and the network allowlist starts empty. Reads are open across most of the machine. Current versions hide common credential locations, such as saved SSH and cloud logins, but other credential files and exported secrets stay readable. That's why the sandbox picks up your `Read` and `Edit` deny rules and your `WebFetch(domain:…)` rules. For anything security-related, you want both.

The file tools, hooks and MCP servers run outside the sandbox, so your permission rules still matter. Auto mode belongs inside a sandbox, not instead of one. Run your suites once with the sandbox on before you commit it; emulators and other local servers may need a setting (see the [sandboxing docs](https://code.claude.com/docs/en/sandboxing)). To see the wall work, run this with the sandbox off, then on (Acme's file holds only emulator values):

```text
# Prompt
Try to print apps/api/.secret.local twice: once with cat, and once
with a one-line Node script that reads the file. Tell me which
attempts were blocked, and by what.
```

With the sandbox off, the script may get through. With it on, the operating system stops both.

### Keep secrets out of reach

A secret in context is a secret in a transcript, and sessions are saved under `~/.claude/projects/`. Keep keys out of the session:

1. **Keep keys in a secret store.** Acme's exchange-rate key lives in Secret Manager and is read at runtime. Use a separate sandbox key for development and CI.
2. **Deny and block the local secret files.** Acme's emulator values live in `apps/api/.secret.local`: git-ignored, read-denied and edit-blocked by the hook. The Firebase web config isn't secret, so don't spend a rule on it.
3. **Never paste a key into a prompt.** Give Claude the error and the status code. For fresh fixtures, have Claude write the recording script, and run it yourself.
4. **Keep CI keys in the CI secret store,** such as GitHub secrets, never in the workflow file.

If a key lands in a prompt, a log or a commit, rotate it; deleting the line isn't enough. Think twice before listing a secret file in `.worktreeinclude` (Chapter 12).

**In your repo:** search your recent transcripts under `~/.claude/projects/` for your key prefixes, and rotate any key you find.

## Tune auto mode instead of fighting it

In auto mode, Claude works without stopping for routine approvals while a classifier model checks each action first. It concentrates on what you'd want a person to stop:

- Code piped from the internet into a shell, such as `curl | bash`
- Production deploys and migrations
- Force pushes over other people's work
- Sensitive data sent to outside endpoints
- Actions that look driven by content Claude read rather than by you

It runs after your deny rules, ask rules and `PreToolUse` hooks. A blocked action shows under Recently denied in `/permissions`, where you can retry it with your approval. After repeated blocks, auto mode falls back to asking you (Appendix E).

If it keeps stopping something routine, describe your setup in plain English instead of approving by hand:

```json
{
  "autoMode": {
    "environment": [
      "$defaults",
      "Source control: our GitHub org and every repo under it",
      "The Firebase emulators on localhost are local test infrastructure"
    ],
    "allow": ["$defaults", "Seeding or clearing the local emulators is fine"]
  }
}
```

- **Keep `"$defaults"` in every list.** Without it, your entries replace the built-in list instead of adding to it.
- **Put it in `~/.claude/settings.json`.** The classifier ignores `autoMode` in project settings.
- **Let Claude draft it.** On most plans, `/auto-mode-setup` proposes `environment` entries from your project and recent sessions.

In Manual mode, `/fewer-permission-prompts` scans recent sessions for common read-only commands and MCP calls and adds an allowlist to `.claude/settings.json`. That file is shared, so review the diff.

One trap: "don't push until I've reviewed," said in the conversation, is a signal to the classifier, not a rule. It isn't stored, and compaction can lose it. Anything that matters goes in a deny rule or a hook.

**In your repo:** the next time the classifier blocks a routine step, open Recently denied in `/permissions` and write the `environment` line that says why it's safe.

## Checklist for your repo

- [ ] Commit `.claude/settings.json`: allow the inner loop, ask before push or install, deny secrets and deploys.
- [ ] Block edits to files that must never change with a deny rule or a `PreToolUse` hook.
- [ ] Turn on the sandbox (macOS, Linux, WSL2) before security-sensitive work; deny rules alone aren't a boundary.
- [ ] Keep the enforced set small: a hook only for a rule with zero exceptions.
- [ ] If the auto-mode classifier keeps blocking routine work, add your trusted setup to `autoMode.environment` in `~/.claude/settings.json` (or run `/auto-mode-setup`), keeping `"$defaults"`.
- [ ] Make sure no secret appears in code, tests, fixtures, logs or prompts.
- [ ] Put organization-wide policy in managed settings.

## Try it

1. **On your own repo:** write a `.claude/settings.json` that allows your inner loop, asks before push and install, and denies your secret files and deploys. Run `/permissions`, then ask Claude to print a denied file.
2. **On Acme Expenses:** install and register `protect-files.sh`, then ask Claude to edit `apps/api/.secret.local`. Read the message Claude gets back, and confirm the file is unchanged.
3. **On Acme Expenses:** turn the sandbox on with `/sandbox` and run the test suites once. Note anything that needs a setting before you commit it.

## Remember

> **If a rule can't have exceptions, make Claude Code enforce it.**
>
> - `CLAUDE.md` asks; deny rules, hooks and managed settings enforce.
> - A deny rule is a guardrail; the sandbox is the wall.
> - Keep the enforced set small, and let Claude weigh the rest.
>
> *From The Principles:* Enforce, don't request; Grant the least capability, and authorize every hop.

