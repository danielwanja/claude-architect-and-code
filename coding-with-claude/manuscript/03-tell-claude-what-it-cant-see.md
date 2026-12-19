# Chapter 3. Tell Claude What It Can't See

*What Claude knows decides what Claude does. This chapter shows where each kind of knowledge belongs, so a fresh session starts right without a briefing: a short `CLAUDE.md`, path-scoped rules, a Skill, a subagent and an MCP server or two.*

**You'll set up:** a short `CLAUDE.md`, a path-scoped rules file, one Skill, one test-runner subagent, project-scope MCP servers, and a progress file for work that spans sessions.

A hospital's internal tools team built a staff-scheduling app. Every Claude Code session began with someone explaining, again, that shift times are stored in UTC. On a busy afternoon nobody did, and Claude wrote a report that grouped night shifts by local date. It double-counted every shift that crossed midnight. Their first fix, pasting the whole wiki into one instructions file, buried the UTC rule between a style guide and a deploy checklist.

Their second fix worked. They cut the file to a short page: the commands, the UTC rule, and where the rules live. The deploy checklist became a procedure Claude loads only when asked. Nobody changed the model. They changed what it saw.

## Tell Claude what it can't see, and nothing more

Claude reads your code well and finds the layout, the conventions and the test framework on its own. What it can't find is what was never in the repo: a decision made in a meeting, a deploy process in one person's head.

Anthropic's best-practices guide gives a two-question test before you write anything down for Claude. Could it find this by reading the code? Would it actually go and look? If both answers are yes, leave it out.

Anthropic's article on [effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) explains why less is more: the more a context holds, the weaker the model's grip on any one detail. Three habits follow:

- **Load the essentials up front; fetch the rest on demand.**
- **Point, don't paste.** Name a file and let Claude read it.
- **Keep output short.** A test run that prints only failures beats one that prints everything.

Claude Code gives each kind of context its own place:

| Kind of context | Where it goes | When it loads |
| --- | --- | --- |
| Facts every task needs | `CLAUDE.md` | Every session, at launch |
| Rules for one area | `.claude/rules/` with `paths` | When Claude touches a match |
| Your own preferences | `CLAUDE.local.md` | Every session, just for you |
| A repeatable procedure | A Skill | Description always; body on use |
| Parallel or noisy side work | A subagent | Own window; a summary returns |
| Live system state | An MCP server | Names up front; output on use |
| Must happen every time | A hook (Chapter 5) | Runs as code, not as context |

**In your repo:** list the three things you most often explain to Claude at the start of a session, and decide which row each one belongs in.

## Write a CLAUDE.md that earns every line

`CLAUDE.md` loads into every session, so every line costs a little attention on every task. It should hold the commands that check the work, places where the code misleads, decisions that aren't in the repo, and anything you've corrected twice. Acme's:

```markdown
## Commands
- npm test                 # unit tests (Vitest), all workspaces
- npx vitest run <file>    # one test file
- npm run test:emu         # API + rules tests inside the emulators
- npm run typecheck
- npm run lint

## Rules
- Money is integer cents + currency code. Never floats.
- Business rules live only in packages/shared/src/rules.
- Every API change updates openapi.yaml and its contract tests.

## House libraries
- HTTP: ky, configured on the instance. No hand-written retry loops.
- React server state: TanStack Query. No fetching in useEffect.
- Validation: the shared Zod schemas.
- Ask before adding a dependency that overlaps one of these.

## Gotchas
- packages/shared/openapi.yaml is generated from Zod. Don't hand-edit.
- Emulator suites share ports: run one at a time.
```

The commands tell Claude how to check its work, and nothing more. A line like "typecheck before you finish" would work most of the time; Chapter 4's `Stop` hook makes it every time. The rules are decisions the code doesn't reveal. The house libraries stop Claude from hand-writing a retry loop or cache (Chapter 7). The gotchas mark where the repo misleads.

Leave these out:

- **Architecture and file layout.** Claude reads the repo itself.
- **Style the linter enforces.** `npm run lint` teaches better than a paragraph.
- **Procedures you need sometimes.** Those are Skills.
- **Rules with no exceptions.** `CLAUDE.md` is context, not enforcement (Chapter 5).
- **Secrets.** Never.

If a line keeps getting missed, adding IMPORTANT won't save it: shorten the file, or make the rule a hook. The [memory docs](https://code.claude.com/docs/en/memory) suggest staying under 200 lines. `/doctor` suggests cuts, and `/doctor prompt-audit` flags stale or contradictory lines.

Claude also keeps notes of its own. Auto memory saves what it learns, such as a build command or a correction you gave twice, to a `MEMORY.md` index on your machine, and loads the start of it each session. Those notes are hints, not orders: Claude Code no longer presents `MEMORY.md` as instructions to follow exactly. So a rule that must hold goes in `CLAUDE.md`, or in a hook. When a memory turns out to matter to everyone, move it into the committed `CLAUDE.md`, where the team can review it.

### Get a first draft, then put it where the team can see it

`/init` writes a starter file from your codebase, or suggests improvements to an existing one. Expect to delete more than you add. Use it when you want a second opinion:

```text
# Prompt
Read CLAUDE.md line by line. For each line, answer two questions:
could you learn this by reading the code, and would you actually
go and look? List the lines where both answers are yes, so we can
cut them, and the gotchas or decisions you think are missing.
```

Commit the project file as `./CLAUDE.md` or `./.claude/CLAUDE.md`. Personal preferences go in `CLAUDE.local.md`, which you git-ignore, or in `~/.claude/CLAUDE.md`. Claude Code joins them all, broadest first. A subdirectory file, such as `apps/web/CLAUDE.md`, loads only when Claude works there.

`/memory` opens these files, and `/context` shows which loaded. If your team keeps an `AGENTS.md`, import it with `@AGENTS.md`; Claude Code reads it on its own only when there's no `CLAUDE.md`.

### Use imports and path-scoped rules to stay short

A line such as `- Git workflow: @docs/git-workflow.md` imports another file. Imports don't save context, since an imported file loads like inline text, so name a big file such as `openapi.yaml` instead.

For rules that matter in one area, add a file under `.claude/rules/` with a `paths` filter. Acme's `.claude/rules/api.md` loads only when Claude touches API code:

```markdown
---
paths:
  - "apps/api/src/**/*.ts"
---
- Validate every request body with the shared Zod schema.
- Keep app.ts free of firebase-functions imports.
```

`paths` is the only field rules files read; without it, the file loads at launch.

**In your repo:** run `/init`, cut every line where both test answers are yes, add your one-test-file command, and check `/context`.

## Turn repeatable procedures into Skills

Some knowledge you need only now and then, but exactly right when you do. Adding an Acme endpoint touches the shared schema, a route and its tests, always in the same order. That's a Skill: a folder under `.claude/skills/` with a `SKILL.md` file. Claude sees each Skill's description in every session but reads the body only when a task calls for it, so a long procedure doesn't weigh on unrelated work.

Here's `.claude/skills/add-endpoint/SKILL.md`:

```markdown
---
name: add-endpoint
description: Add or change an Acme /v1 API endpoint, schema to tests.
---
Add this endpoint: $ARGUMENTS

1. Read apps/api/src/routes/expenses.ts and its tests for patterns.
2. Define request and response Zod schemas in packages/shared.
3. Add the route; validate input with the shared schema.
4. Add supertest cases: success, invalid input, no token, not allowed.
5. Run npm run typecheck and npm run test:emu. Paste the output.
```

Start it yourself with the endpoint as the argument. Claude Code puts what you type after the name where `$ARGUMENTS` appears:

```text
/add-endpoint GET /v1/expenses/{id}/history
```

Claude can also start a Skill on its own when a task matches the description, so write the description plainly. Keep `SKILL.md` under 500 lines, and move reference material into files beside it.

For a procedure with side effects, such as cutting a release, add `disable-model-invocation: true` to the frontmatter; then only you can start it. Old custom commands in `.claude/commands/` still work, since commands merged into Skills. `/skills` lists what's available, and the [Skills docs](https://code.claude.com/docs/en/skills) list every field.

**In your repo:** save the procedure you last explained to Claude step by step as a Skill, and run it once.

## Send side work to subagents, and know what it costs

A subagent works in its own fresh context window and returns a summary. Claude already delegates on its own, sending broad searches to the built-in Explore subagent, for example. Anthropic's guide names four situations where subagents pay off:

- **Parallel work.** Independent pieces run at once, so the task finishes sooner.
- **Noisy output.** A full test run or a wide search stays out of your conversation.
- **Independent review.** A reviewer that never saw the code being written isn't swayed by the reasoning behind it.
- **Fewer tools.** A task gets less power than your session, such as a runner that can't edit.

They cost tokens: each sends its own requests against the same usage, and may first re-gather context you already had. And delegating doesn't buy a smarter answer, since it's the same model or a smaller one. A fresh reviewer helps only because it hasn't seen your reasoning.

Acme's first custom subagent is a test runner, `.claude/agents/test-runner.md`:

```markdown
---
name: test-runner
description: Runs Acme's checks and reports only failures. Use proactively.
tools: Bash, Read, Grep, Glob
model: haiku
---
Run the commands you were given, or npm run typecheck then npm test.
Never edit files and never try to fix a failure. Reply with each
command, pass and fail counts, and for each failure the test name,
file and key error lines. Under 40 lines.
```

Only `name` and `description` are required; the description tells Claude when to delegate. `tools` leaves out the edit tools, and Claude Code enforces that list. It keeps Bash to run the checks, so "never edit" is still a request. `model: haiku` suits a simple job (Chapter 1), and the short reply keeps your session quiet.

Commit the file; personal subagents go in `~/.claude/agents/`. Or ask Claude to write one.

Use it when a check's output is long and you only need the failures:

```text
# Prompt
Use the test-runner subagent to run npm run test:emu and report
what failed. Then fix only the first failure.
```

`/usage` shows what each subagent type costs. Chapter 11 builds a read-only reviewer the same way.

**In your repo:** create a test-runner subagent with your own check commands, and compare `/usage` before and after one run.

## Connect live context with MCP

Some context is live: the data in a collection, the users in the Auth emulator, a screen in a browser. If the system has a CLI, such as `gh`, that's usually the easiest way in. For the rest, the Model Context Protocol (MCP) connects Claude Code to servers that provide tools.

Acme uses two. The Firebase MCP server, built into the Firebase CLI, offers tools such as `firestore_query_collection`, `auth_get_users` and `firebase_validate_security_rules`; run `/mcp` to see your version's tools. The Playwright server, `@playwright/mcp`, lets Claude drive a browser to check a screen it just built. Add both at project scope; the options come before the name, and the server's command after `--`:

```bash
claude mcp add --scope project firebase \
  -- npx -y firebase-tools@latest mcp --only firestore,auth,functions
claude mcp add --scope project playwright -- npx @playwright/mcp@latest
```

`--only` limits Firebase to the features Acme uses. Commit the `.mcp.json` these commands write, so the team shares the servers. Tool definitions are deferred, so only names and instructions sit in context until Claude calls a tool. Big results are capped (Appendix E), so ask narrow questions, such as one filtered query. Turn off servers you don't use in `/mcp`.

Treat each server as code you chose to trust. Interactive sessions ask before using a project's servers, but `claude -p` runs load them without asking. Servers that read outside content can carry prompt injection (Chapter 11). The Firebase server can also deploy; Chapter 5 writes the permission rule that keeps deploys a human decision.

If you work in a typed language, install a [code intelligence plugin](https://code.claude.com/docs/en/plugins/code-intelligence), so Claude sees type errors after each edit and jumps straight to definitions.

**In your repo:** for each system Claude needs, check for a CLI first; add an MCP server only where there isn't one, and commit `.mcp.json`.

## Keep long sessions healthy: compact, restart, hand off

Claude Code compacts a long conversation before the window fills. Summaries lose detail, though, and an instruction from early in the session can drop out. That's why lasting rules belong in `CLAUDE.md`, not in a message.

Steer it with a focus, such as `/compact keep the receipt rule and the failing tests`. On a long session, `/compact` is itself a big request, because it reads the whole conversation. To steer every compaction, add a `## Compact Instructions` section to `CLAUDE.md`, such as "Keep the current plan, files changed and failing test names."

### Know when to start fresh

Compaction keeps a session going, not focused. Start a new one when:

- **You start a new task.** `/clear` costs nothing, and the next task stops paying for the last one's history.
- **A correction has failed twice** (Chapter 2).
- **Claude keeps forgetting decisions** after each compaction.
- **One huge output keeps refilling the window.**

### Hand off with a progress file

Starting fresh isn't starting from zero, if you write things down. Anthropic's article on [harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) describes the pattern. Each session reads a progress file and the git log, does one piece of work, commits, and updates the file. For a multi-session Acme task, `PROGRESS.md` at the repo root is enough:

```markdown
# Progress: receipt required over $75
- Done: shared rule + unit tests (committed)
- Next: API rejects submit without a receipt; supertest cases
- Decision: compare USD cents; over 7,500, not equal
- Check: npm run typecheck && npm test && npm run test:emu
```

Use it when you end a session before the work is finished:

```text
# Prompt
Update PROGRESS.md: what's done, what's next, decisions we made,
and how to check the work. Commit it with the code.
```

Use it when you start the next session:

```text
# Prompt
Read PROGRESS.md and the last five commits, then do the next item.
```

Chapter 10 extends this for long unattended runs.

**In your repo:** end today's session with the hand-off prompt, and start tomorrow's with the pick-up prompt instead of a briefing.

## Checklist for your repo

- [ ] Run `/init`, then delete every line Claude could learn by reading the code.
- [ ] List the exact commands: install, build, test, one test file, typecheck, lint.
- [ ] Add the decisions, gotchas and misleading code that the repo doesn't reveal.
- [ ] Leave out architecture, file layout and style your linter already enforces.
- [ ] Move rules for one area into `.claude/rules/` with a `paths:` filter.
- [ ] Turn repeatable procedures into Skills; add `disable-model-invocation: true` to side-effect Skills so only you can start them.
- [ ] Prefer a CLI to an MCP server; commit only servers you trust; disable the rest in `/mcp`.

## Try it

1. **On your own repo:** run `/init`, then cut every line where both answers to the two-question test are yes. Add the command that runs one test file. Run `/context` to confirm the file loaded.
2. **On Acme Expenses:** create the `add-endpoint` Skill from this chapter. Run `/add-endpoint GET /v1/expenses/{id}/history` in plan mode, and check that the plan follows every step.
3. **On Acme Expenses:** create the test-runner subagent and ask Claude to use it on `npm run test:emu`. Compare what lands in your session with running the command directly, then check `/usage`.

## Remember

> **Give Claude the few things it can't learn from the code, in the place where each one belongs.**
>
> - `CLAUDE.md` holds facts for every task; Skills hold procedures for some.
> - Subagents buy parallelism, quiet logs and fresh eyes, for extra tokens.
> - Write progress down, so a fresh session can pick it up.
>
> *From The Principles:* Fit the model with evidence, then spend context deliberately.

