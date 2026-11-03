# Chapter 3. Context Is the Job

*What Claude knows decides what Claude does. This chapter shows you where each kind of knowledge belongs, and builds Acme's context kit: the `CLAUDE.md`, a Skill, a subagent and two MCP servers. It also shows you how to keep long sessions sharp.*

A hospital's internal tools team built a staff-scheduling app. Every new Claude Code session started the same way. Someone explained, again, that shift times are stored in UTC. Someone pasted, again, the command that runs tests against the local database. On a busy afternoon nobody did, and Claude wrote a report that grouped night shifts by local date. It looked right. It double-counted every shift that crossed midnight.

Their first fix was to paste the whole wiki into one instructions file. Claude still missed the UTC rule, buried between a style guide and a deploy checklist.

Their second fix worked. They cut the file to a short page: the commands, the UTC rule, and where the rules live. The deploy checklist became a procedure Claude loads only when asked. New sessions started right, without a briefing. Nobody had changed the model. They had changed what it saw.

## Tell Claude what it can't see, and nothing more

Current models have very large context windows, and Claude Code compacts automatically, so running out of room is rarely the problem. Getting the right things in front of Claude is. Anthropic's best-practices guide puts it simply: only write down what Claude can't find by reading the repo, or what it would otherwise rediscover every session. Claude reads your code well. It finds the layout, the conventions and the test framework on its own. It can't find a decision made in a meeting, a deploy process in one person's head, or the reason money is never a float.

The guide offers a two-question test before you write anything down. Could Claude find this by reading the code? Would it actually go and look? If both answers are yes, leave it out.

Focus still pays. Anthropic's article on [effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) explains why: the more a context holds, the weaker the model's grip on any one detail. Every line you load also costs a little on every request. For coding, that turns into a few habits:

- **Load the essentials up front, and fetch the rest on demand.** The article points to Claude Code itself as the example. It loads `CLAUDE.md` at the start and uses search tools to pull in files as it needs them.
- **Point, don't paste.** Name a file and let Claude read it.
- **Keep output short.** A test run that prints only failures beats one that prints everything.
- **Write at the right altitude.** Give rules and reasons, not a script for every keystroke, and not vague advice either.

Claude Code gives you a place for each kind of context. Choosing the right one is most of the job:

| Kind of context | Where it goes | When it loads |
| ------------ | -------------- | -------------- |
| Facts every task needs | `CLAUDE.md` | Every session, at launch |
| Rules for one area | `.claude/rules/` with `paths` | When Claude touches a match |
| Your own preferences | `CLAUDE.local.md` | Every session, just for you |
| A repeatable procedure | A Skill | Description always; body on use |
| Parallel or noisy side work | A subagent | Own window; a summary returns |
| Live system state | An MCP server | Names up front; output on use |
| Must happen every time | A hook | Runs as code, not as context |

The rest of this chapter fills in that table for Acme.

## Write a CLAUDE.md that earns every line

`CLAUDE.md` is the file Claude Code loads into every session. It's where you put what Claude can't figure out by reading the code, and would get wrong without being told. Here is Acme's:

```markdown
# Acme Expenses

## Commands
- npm run dev        # web + api against the Firebase emulators
- npm test           # unit tests (Vitest), all workspaces
- npm run test:emu   # API + rules tests inside the emulators
- npm run test:e2e   # Playwright end-to-end tests
- npm run typecheck
- npm run lint

## Rules
- Money is integer cents + currency code. Never floats.
- Business rules live in packages/shared/src/rules. UI and API import
  them; never re-implement a rule in a component or a route.
- Every API change updates openapi.yaml and its contract tests.
- Run typecheck and the affected tests before you say a task is done.

## House libraries
- HTTP: ky. Configure timeout and retry on the instance; never write
  retry loops, backoff or Retry-After handling by hand.
- React server state: TanStack Query. No fetching in useEffect.
  Query keys come from the factories in apps/web/src/queries.
- Validate every response with the @acme/shared Zod schema
  (ky's .json(Schema)).
- Ask before adding a dependency that overlaps one of these.

## Gotchas
- packages/shared/openapi.yaml is generated from Zod. Don't hand-edit.
- Emulator suites share ports and the demo-acme project: one at a time.
```

It's short on purpose. The commands tell Claude how to check its work. The rules are the conventions Claude would break without being told. Nothing in the code says "never use floats for money," and plenty of example code online does. The house libraries work the same way. Without them, Claude will happily write its own retry loop or cache, because so much example code does. Naming the libraries in `CLAUDE.md` heads that off most of the time, and Chapter 5 shows what it saves and how to enforce it. The gotchas are places where the repo misleads: `openapi.yaml` looks like a file you edit, but it isn't. Notice what's missing: no tour of the folders. Claude reads the repo itself.

Claude reads every line of `CLAUDE.md` on every task, relevant or not, so keep only the lines that pass the two-question test. Anthropic's best-practices guide adds a warning about emphasis. Shouting rarely rescues a line Claude keeps missing. Usually the file is too long and the line is buried, or the line is really a rule with no exceptions, and that belongs in a hook.

Leave these out of `CLAUDE.md`:

- **Architecture and file layout.** Claude reads the repo itself, usually faster than you could explain it. Describe only what isn't in the code.
- **Style the linter enforces.** `npm run lint` is a better teacher than a paragraph.
- **Procedures you use sometimes.** "How to add an endpoint" belongs in a Skill, which loads only when needed.
- **Anything that must happen every time.** `CLAUDE.md` is advisory, and Claude treats it as context, not configuration. To block an action no matter what, use a hook. Chapter 11 shows how.
- **Secrets.** Never.

The [memory docs](https://code.claude.com/docs/en/memory) suggest keeping each file under 200 lines. Acme's is about 30. When a line keeps getting ignored, `/doctor` can suggest cuts, and `/doctor prompt-audit` flags lines written for older models or pointing at files that no longer exist.

### Get a first draft, then put it where the team can see it

You don't have to start from a blank page. Run `/init` and Claude Code analyzes the repo and writes a starter file with build commands, test instructions and conventions. If a `CLAUDE.md` already exists, `/init` suggests improvements instead of overwriting it. Treat its output as a draft. Expect to delete more than you add: cut anything Claude could find by reading the code, and add the rules only your team knows.

Put the project file at `./CLAUDE.md` or `./.claude/CLAUDE.md` and commit it. Everyone gets the same baseline. Personal preferences go in `./CLAUDE.local.md`, which you add to `.gitignore`. Preferences for all your projects go in `~/.claude/CLAUDE.md`. Claude Code loads all of these and joins them, from the broadest to the most specific, rather than letting one replace another.

A `CLAUDE.md` in a subdirectory, such as `apps/web/CLAUDE.md`, loads only when Claude reads or edits a file there. That's a cheap way to keep web-only advice out of API sessions.

Run `/memory` to open these files and edit them. Run `/context` to check which ones actually loaded; they're listed under memory files. If your team already keeps an `AGENTS.md`, add the line `@AGENTS.md` to `CLAUDE.md` so both tools read the same rules.

### Use imports and path-scoped rules to stay short

A `CLAUDE.md` can import other files with `@path`. Paths are relative to the importing file, and imports can nest up to four hops deep:

```markdown
## More
- Git workflow: @docs/git-workflow.md
```

Imports keep the file tidy, but they don't save context. An imported file loads just like inline text. So don't import a big file, like `openapi.yaml`, just because it's relevant. Point to it instead, and let Claude read it when it needs it.

For rules that apply to one area, use `.claude/rules/`. A rules file with a `paths` field loads only when Claude touches a matching file:

```markdown
---
paths:
  - "apps/api/src/**/*.ts"
---

# API rules

- Validate every request body with the shared Zod schema.
- Keep app.ts free of firebase-functions imports.
- Bind secrets with defineSecret in index.ts only.
```

`paths` is the only frontmatter field that rules files read. A rules file without it loads at launch, like `CLAUDE.md` does. A second file, scoped to `apps/web/src/**/*.tsx`, can hold the UI rules.

## Turn repeatable procedures into Skills

Some knowledge you need only now and then, but you need it exactly right when you do. Adding an API endpoint at Acme is like that. It touches the shared schema, the OpenAPI file, a route, and tests, always in the same order. That's a Skill.

A Skill is a folder with a `SKILL.md` file. Claude loads the Skill's description into every session, so it knows the Skill exists. The full instructions load only when the Skill is used. You can invoke it yourself with `/skill-name`, and Claude can invoke it when a task matches the description. Here's Acme's, at `.claude/skills/add-endpoint/SKILL.md`:

```markdown
---
name: add-endpoint
description: Add or change an Acme /v1 API endpoint, schema to tests.
---
# Add an API endpoint

Endpoint: $ARGUMENTS

1. Read apps/api/src/routes/expenses.ts and its tests to match
   the existing patterns.
2. Define request and response Zod schemas in packages/shared.
   Export the types from there.
3. Register the path with the OpenAPI generator in packages/shared.
   Regenerate openapi.yaml and commit it.
4. Add the route in apps/api/src/routes. Validate input with the
   shared schema. Call rules from packages/shared/src/rules.
5. Return errors in the same shape the existing routes use.
6. Add supertest cases in apps/api/test: success, invalid input,
   missing token, and a user who isn't allowed.
7. Run npm run typecheck and npm run test:emu. Paste the output.
```

Run it with the endpoint as the argument. Claude Code puts the text you type after the Skill name where `$ARGUMENTS` appears:

```text
/add-endpoint GET /v1/expenses/{id}/history
```

A few rules keep Skills useful. The description drives when Claude picks the Skill, so make it plain and specific. Keep `SKILL.md` under 500 lines, and move long reference material into supporting files in the same folder. For a procedure with side effects, such as a deploy, add `disable-model-invocation: true` to the frontmatter. Then only a person can start it. Run `/skills` to list the Skills available in a session.

If your team has old custom commands in `.claude/commands/`, they still work. Custom commands have been merged into Skills, and both create a `/name` you can run. The [Skills docs](https://code.claude.com/docs/en/skills) list every frontmatter field.

## Send side work to subagents, and know what it costs

A subagent runs a task in its own fresh, isolated context window, and only a summary comes back to your session. Claude already delegates on its own when it sees a reason to, such as a broad search. Anthropic's best-practices guide names the situations where subagents pay off:

- **Parallel work.** Independent pieces run at the same time, so the whole task finishes sooner.
- **Noisy output.** A full test run or a repo-wide search stays out of your main conversation, where it would ride along for the rest of the session.
- **Independent review.** A reviewer that never saw how the code was written isn't swayed by the reasoning behind it.
- **Fewer tools.** A task can get less power than your main session, such as a runner that can't edit.

Subagents aren't free. Each one sends its own requests, which count against the same usage as your main session. A fresh one may also need to gather context your session already had. And delegating doesn't buy a smarter answer; by default it's the same model or a smaller one. A fresh reviewer helps because it hasn't seen your reasoning. That's a different thing from delegating.

Claude Code has built-in subagents. **Explore** is fast and read-only. **Plan** does read-only research in plan mode. **General-purpose** has all tools. You can also write your own. Acme's first is a test runner, saved as `.claude/agents/test-runner.md`:

```markdown
---
name: test-runner
description: Runs Acme's checks and reports only failures. Use proactively.
tools: Bash, Read, Grep, Glob
model: haiku
---
You run checks for the Acme Expenses monorepo and report briefly.

1. Run the commands you were given. If none were given, run
   npm run typecheck, then npm test.
2. If the change touches apps/api or firestore.rules, also run
   npm run test:emu.
3. Never edit files and never try to fix a failure.
4. Reply with the commands you ran, pass and fail counts, and for
   each failure: test name, file, and the key lines of the error.
   Keep the reply under 40 lines.
```

`name` and `description` are required, and the description tells Claude when to delegate. "Use proactively" invites Claude to call it unasked. `tools` limits what it can do, so this one has no edit tools. `model: haiku` follows Anthropic's cost guidance for simple subagent tasks, and the short reply keeps its report from filling your session anyway. Custom subagents load your `CLAUDE.md` files, so this one knows Acme's commands. Run `/usage` now and then to see what share of your usage each subagent type takes.

You can also call it by name:

```text
# Prompt
Use the test-runner subagent to run npm run test:emu and report
what failed. Then fix only the first failure.
```

Commit the file so the whole team gets it. Project subagents live in `.claude/agents/`, and personal ones in `~/.claude/agents/`. Create them by editing those folders directly, or ask Claude to write one for you. Chapter 11 adds a read-only reviewer subagent, which uses the same idea: a fresh context isn't biased toward code it just wrote. The [subagents docs](https://code.claude.com/docs/en/sub-agents) cover the other frontmatter fields.

One caution from the checkpointing docs: edits made by subagents usually aren't restored by `/rewind`. If a subagent edits files, use git to undo them.

## Connect live context with MCP

`CLAUDE.md` and Skills hold what doesn't change often. Some context is live: the Security Rules deployed right now, the users in the Auth emulator, the data in a collection, what the app looks like in a browser. The Model Context Protocol (MCP) lets Claude Code connect to servers that provide tools for that.

Acme uses two. The Firebase MCP server is built into the Firebase CLI. It gives Claude tools such as `firebase_validate_security_rules`, `firebase_get_security_rules`, `firestore_query_collection`, `auth_get_users`, `auth_update_user` (which can set a custom claim) and `functions_get_logs`. The Playwright MCP server, `@playwright/mcp`, lets Claude drive a browser against the running app. That's how Claude can check a screen it just built, instead of guessing.

Add both at project scope, so they're written to `.mcp.json` at the repo root and shared through git. For a local server, the options come before the name, and the server's command comes after `--`:

```bash
claude mcp add --scope project firebase \
  -- npx -y firebase-tools@latest mcp --only firestore,auth,functions
claude mcp add --scope project playwright -- npx @playwright/mcp@latest
claude mcp list
```

The Firebase server's `--only` flag limits which tool groups load; core tools always load. It uses your Firebase CLI login. The [Firebase docs](https://firebase.google.com/docs/ai-assistance/mcp-server) also offer a plugin route, but a checked-in `.mcp.json` is easier for a team to review.

Commit the `.mcp.json` these commands write. The exact fields can vary by version, but each local server entry has a `command` and its `args`. Claude Code reads an entry with no `type` as a local (stdio) server, so a hand-written file like this one also works:

```json
{
  "mcpServers": {
    "firebase": {
      "command": "npx",
      "args": ["-y", "firebase-tools@latest", "mcp",
        "--only", "firestore,auth,functions"]
    },
    "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] }
  }
}
```

MCP is cheap until you use it. Tool definitions are deferred, so only tool names and instructions take up context until Claude calls a tool. Large results are another matter. Claude Code warns when one MCP result passes 10,000 tokens and caps it by default. So ask narrow questions: one collection, a filtered query, one page.

Treat each server as code you're choosing to trust. Interactive sessions ask before using servers from a project's `.mcp.json`, but `claude -p` runs load them without asking. Servers that fetch outside content can expose you to prompt injection. And the Firebase server has a deploy tool. Keep deploys a human decision: add `mcp__firebase` to the `ask` list in your permission rules, so every Firebase tool call needs your approval.

MCP isn't always the best tool. Anthropic's best-practices guide notes that when a system has a CLI, such as `gh` or `gcloud`, that's usually the easiest way in. Connected servers also add their tool names to every session, so turn off the ones you don't use in `/mcp`.

## Keep long sessions healthy: compact, restart, hand off

A long session rarely runs out of room, because Claude Code compacts automatically before the window fills. It clears older tool output first, then summarizes the conversation. Summaries lose detail, though, and instructions from early in the session can drop out. That's why the docs say lasting rules belong in `CLAUDE.md`, not in a message.

You can steer compaction. Run `/compact` with a focus, such as `/compact Focus on the receipt rule and failing tests`. You can also add a section to `CLAUDE.md` that tells every compaction what to keep:

```markdown
## Compact Instructions
- Keep the current plan, files changed, and failing test names.
- Drop full test logs once the failure is fixed.
```

### Know when to start fresh

Compaction keeps a session going, but it doesn't keep it focused. Start a new session when:

- You're starting a new task. Run `/clear` first. It costs nothing, and the next task stops paying for the last one's history.
- You've corrected the same mistake twice and it's still wrong.
- Claude keeps forgetting decisions after each compaction.
- One huge output keeps refilling the window. Claude Code stops auto-compacting after a few tries and shows a "thrashing" error.

Starting fresh doesn't mean starting from zero, if you write things down.

### Hand off with a progress file

Anthropic's article on [harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) describes a simple pattern. Each session reads a progress file and the git log, works on one feature, then commits and updates the file. The next session picks up from the notes, not from a stale conversation. The context engineering article calls this structured note-taking.

For a multi-session Acme task, ask Claude to keep a `PROGRESS.md` at the repo root:

```markdown
# Progress: receipt required over $75

## Done
- Shared rule + unit tests (committed)

## Next
- API: reject submit without a receipt; supertest cases

## Decisions
- Compare amountBase (USD cents); over 7,500, not equal.

## Check
- npm run typecheck && npm test && npm run test:emu
```

Then end each session with one prompt:

```text
# Prompt
Update PROGRESS.md: what's done, what's next, decisions we made,
and how to check the work. Commit it with the code.
```

The next session starts with "Read PROGRESS.md and the last five commits, then do the next item." The harness article used a JSON feature list for this, because the model was less likely to overwrite it than Markdown. For a long list of items, consider JSON with a `passes` flag per item.

You can even re-inject the file after every compaction. A `SessionStart` hook with the `compact` matcher runs a command when a session resumes after compaction, and its output goes into Claude's context. Put it in `.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [{
      "matcher": "compact",
      "hooks": [{
        "type": "command",
        "command": "cat \"$CLAUDE_PROJECT_DIR\"/PROGRESS.md 2>/dev/null || true"
      }]
    }]
  }
}
```

Now the plan survives compaction word for word, instead of as a summary of a summary. The `2>/dev/null || true` makes the hook exit quietly when there's no `PROGRESS.md`, which is most of the time.

## Dos and don'ts

| Do | Don't |
| ------------------------ | ---------------- |
| Write down only what Claude can't learn from the repo: commands, conventions, gotchas. | Describe your architecture and file layout in `CLAUDE.md`. |
| Move a line Claude keeps missing into a hook, or shorten the file. | Add IMPORTANT or capital letters to the line. |
| Put area rules in `.claude/rules/` with `paths`. | Load web-only advice into every API session. |
| Turn a procedure you repeat into a Skill. | Retype the same long instructions every week. |
| Use subagents for parallel work, noisy output and fresh review. | Delegate a task just to get a better answer. |
| Check in `.mcp.json` and review each server you trust. | Point a server that can deploy at production by default. |
| Hand off long tasks with a committed `PROGRESS.md`. | Resume a bloated session just to keep its history. |

## Try it on Acme Expenses

1. Run `/init` in the Acme repo and compare its output with the `CLAUDE.md` in this chapter. Keep the canonical file. Add one rule your team would need, and cut any line Claude could find by reading the code. Run `/context` to confirm it loaded.
2. Create `.claude/skills/add-endpoint/SKILL.md` from this chapter. Run `/add-endpoint GET /v1/expenses/{id}/history` in plan mode and check that the plan follows all seven steps.
3. Create `.claude/agents/test-runner.md`. Ask Claude to use it to run `npm run test:emu`. Compare what lands in your session with running the same command directly, then check `/usage` to see what the subagent cost.
4. Add the Firebase and Playwright MCP servers at project scope. Start the emulators, then ask Claude to validate `firestore.rules` with the Firebase server and to open the expense list with Playwright. Commit `.mcp.json`.

## Remember

> **Give Claude the few things it can't learn from the code, in the place where each one belongs.**
>
> - `CLAUDE.md` holds facts for every task; Skills hold procedures for some.
> - Subagents buy parallelism, quiet logs and fresh eyes, for extra tokens.
> - Write progress down, so a fresh session can pick it up.
>
> *From The Principles:* Fit the model with evidence, then spend context deliberately; Configure the team, not just the tool.
