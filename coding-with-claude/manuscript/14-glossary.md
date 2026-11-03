# Glossary

## A

**Acceptance criteria** — The specific, testable conditions a change must meet to count as done. In a slice spec, each one should map to a test.

**Agent loop** — The cycle Claude Code repeats on every task: gather context, take an action with a tool, and check the result.

**Auto mode** — A permission mode in which a classifier model approves Claude's actions in the background instead of asking you. It reduces prompts but doesn't guarantee safety, so pair it with the sandbox.

## B

**Batch (`/batch`)** — A bundled command for one big mechanical change across a codebase. It splits the work into independent units, shows you the plan, then runs each unit in its own worktree and publishes each change separately.

**Brief (whole-pie brief)** — A file written before a long run that says what Claude can't infer: the end state, how it's validated, what's out of scope, the guardrails, a cap and who signs off. Appendix E has a template.

## C

**Cache invalidation** — Marking cached data as out of date so it's fetched again. In TanStack Query, a mutation's `onSuccess` calls `invalidateQueries` with a query key. Every matching query is marked stale, and the ones on screen refetch at once.

**Characterization test** — A test that records what existing code does today, right or wrong. You write these before changing legacy code so you notice any behavior that shifts.

**Checkpoint** — A snapshot of your files and conversation that Claude Code takes at each prompt. You can rewind to one with `/rewind`, but checkpoints don't cover shell commands or remote changes, and they don't replace git.

**CLAUDE.md** — A Markdown file of project instructions that Claude Code loads at the start of every session. It is advice, not enforcement.

**Compaction** — Summarizing a long conversation to free space in the context window. Claude Code does it automatically when context fills, or on demand with `/compact`. Early details can be lost, so keep lasting rules in CLAUDE.md.

**Context window** — Everything the model can see at once: your messages, files it read, tool output and instructions. It is very large on current models, and Claude Code compacts it automatically, so running out is rare. A focused context still gives better answers and costs less, so `/clear` between tasks.

**Contract test** — A test that checks code against an agreed interface, such as `openapi.yaml` or a provider's spec. It fails loudly when either side changes without the other.

**Cycle time** — How long a change takes from its first commit to running in production. It is one of the three team measures in this book, with review rework and escaped defects.

## E

**Emulator** — A local stand-in for a cloud service. The Firebase Local Emulator Suite runs Auth, Firestore, Functions and Hosting on your machine, so tests never touch real data.

**End-to-end test** — A test that drives the real app through a browser the way a user would, across every layer. Acme writes these with Playwright.

**Escaped defect** — A bug found after a change was merged. Counting them, and tracing each to its pull request, tells you whether faster delivery is real.

## G

**Goal condition (`/goal`)** — A completion condition set with `/goal`. After each turn, a separate small model checks it against the conversation, and Claude keeps working until it's met. The evaluator reads only what Claude has shown, so write the condition as evidence.

## H

**Headless mode** — Running Claude Code without the interactive interface, with `claude -p`. It suits scripts and CI, usually with `--bare`, narrow tool permissions and JSON output.

**Hook** — A shell command that Claude Code runs automatically at a fixed point, such as before a tool call or when Claude stops. Unlike CLAUDE.md, a hook is deterministic and can block an action.

**House libraries** — The libraries a team agrees to use for plumbing, named in CLAUDE.md so Claude uses them instead of writing its own. Acme's are ky for HTTP, TanStack Query for server state in React, and the shared Zod schemas.

## I

**ID token** — A short-lived signed token that Firebase Authentication issues to a signed-in user. Acme's API verifies it with `verifyIdToken` on every request from the web app; partners use an API key instead.

**Idempotency** — The property that repeating a request has the same effect as making it once. It lets clients retry writes safely, for example when marking expenses as exported.

## M

**MCP** — The Model Context Protocol, a standard way to connect Claude Code to outside tools and data. Acme's servers are listed in `.mcp.json`.

**Minor units** — The smallest unit of a currency, such as cents for US dollars. Acme stores every amount as an integer in minor units plus a currency code, never as a float.

## O

**OpenAPI** — A standard format for describing an HTTP API: its paths, inputs, outputs and errors. Acme generates its `openapi.yaml` from Zod schemas and commits it for partners.

**Oracle** — Something outside Claude that can say whether the work is right: the old app in a migration, or the designs for a new app. A long run is only safe when it has one.

## P

**Permission mode** — The setting that decides how much Claude does without asking: Manual, auto, acceptEdits, plan, dontAsk or bypassPermissions. Check the docs for the current defaults.

**Permission rule** — An allow, ask or deny entry in a settings file, such as `Bash(npm run lint)` or `Read(./.env)`. Deny wins over ask, and ask wins over allow.

**Plan mode** — A permission mode in which Claude reads and plans but doesn't edit source files. You review and approve the plan before any code changes.

**Playwright** — A browser automation tool used for end-to-end tests.

**Plugin** — A bundle of Skills, subagents, hooks and MCP servers that installs as one unit. Teams use plugins to share the same setup across several repos.

**Prompt injection** — Text that Claude reads as data but that tries to act as instructions. It can hide in code, issues, web pages, dependencies, database fields or MCP results.

## Q

**Query key** — The array that identifies one piece of server data in TanStack Query, such as `["fx", "rate", "EUR", "2026-10-30"]`. It holds every input the query depends on, and nothing else. Acme builds its keys with factories in `apps/web/src/queries`.

## R

**Read-through cache** — A cache your code checks first and fills on a miss: read the cache, call the source if the entry is missing, then store the result. Acme keeps exchange rates in one, in Firestore: past days for good, today's for an hour.

**Regression test** — A test that guards behavior that already works, so a later change can't break it unnoticed.

**Review rework** — How often reviewers send a pull request back for changes. A rising rate usually means slices are too big or context is missing.

## S

**Sandbox** — An operating-system boundary around the shell commands Claude runs. It limits which files they can write and which hosts they can reach. It is off by default.

**Security Rules** — Firebase's rules language, kept in `firestore.rules`, that decides which client reads and writes Firestore allows. Acme tests its rules against the emulator.

**Server state** — Data that lives on a server, of which the UI holds only a copy, such as the list of pending approvals. It can change without the UI knowing, so it needs caching, refetching and invalidation. Acme's web app manages it with TanStack Query.

**Skill** — A folder with a `SKILL.md` file of instructions for a repeatable procedure. Claude loads it when relevant, or you run it as a slash command, such as `/add-endpoint`.

**Slice (vertical slice)** — One user-visible outcome built through every layer at once: data, rules, API, UI and tests. A good slice is small enough to review in under an hour.

**Subagent** — A helper with its own fresh context window, its own tools and its own instructions. It does a side task, such as a review, and returns only a summary.

## T

**Test-driven development** — Writing a failing test first, then the code that makes it pass. With Claude, you review and lock the tests before asking for the implementation.

**Token** — The unit a model reads and writes, roughly a short word or part of a word. Context limits and costs are both measured in tokens.

## V

**Vitest** — A fast test runner for TypeScript and JavaScript. Acme uses it for unit tests and, with supertest, for API tests.

## W

**Worktree** — An extra git checkout of the same repo on its own branch. Worktrees let several Claude Code sessions work in parallel without editing the same files.

**Writer/reviewer pattern** — Using one session to write code and a second, fresh session to review it. The reviewer isn't biased toward code it just wrote.

## Z

**Zod** — A TypeScript library for runtime schemas. Acme defines its data shapes once in Zod and uses them for validation, types and the generated OpenAPI file.
