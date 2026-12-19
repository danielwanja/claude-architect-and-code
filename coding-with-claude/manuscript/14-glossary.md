# Glossary

## A

**Acceptance criteria** — The testable conditions a change must meet to count as done; in a slice spec, each maps to a test.

**Advisory versus enforced instruction** — Claude may decide an advisory one, such as a `CLAUDE.md` line, doesn't apply; Claude Code applies an enforced one, such as a deny rule, every time.

**Agent loop** — The cycle Claude Code repeats on every task: gather context, act with a tool, check the result.

**Agentic harness** — The layer around the model that provides tools and manages what it sees: Claude Code itself.

**Auto memory** — Notes Claude Code saves for itself on your machine and loads at session start.

**Auto mode** — A permission mode in which a classifier reviews risky actions instead of asking you.

## B

**`--bare`** — A `claude -p` flag that skips hooks, Skills, MCP servers and `CLAUDE.md`, and needs an API key or provider credentials.

**`/batch`** — Splits one large, mechanical change into units, each in its own worktree.

**Brief** — The file that sets up a long run: end state, validation, scope, guardrails, cap and sign-off (Chapter 10; template in Appendix D).

## C

**Characterization test** — A test that records what existing code does today, right or wrong.

**Checkpoint** — A snapshot taken at each prompt, restored with `/rewind`; it doesn't undo shell-only or remote changes.

**Claude Approvals** — A pull request check that reports who still has to approve, from a policy in `.claude/approvals.yml`. It can let Claude approve where the policy allows. Part of Claude Ship.

**Claude Ship** — Organization agents for GitHub pull requests on Team and Enterprise plans: Code Review, PR Steward and Claude Approvals.

**`CLAUDE.md`** — Project instructions loaded into every session: commands, decisions, gotchas and house libraries.

**`CLAUDE.local.md`** — Your personal, git-ignored companion to `CLAUDE.md`.

**`/code-review`** — A bundled command that hunts for bugs in a fresh subagent. It doesn't take a spec.

**Compaction** — Summarizing a long conversation to free context, automatically or with `/compact`.

**Context window** — Everything Claude can see in a session: messages, files read, command output and instructions.

**Contract test (drift test)** — A test that fails when code and its agreed interface, such as an OpenAPI file, disagree.

**Cycle time, review rework, escaped defects** — The three team measures (Chapter 12).

## D

**`dontAsk`** — A permission mode that denies anything not pre-approved instead of prompting.

## E

**Effort level** — The main control for how hard Claude thinks, set with `/effort`.

**End-to-end test** — A test that drives the running app through a browser, across every layer.

**Explore subagent** — The built-in, read-only search subagent; it uses the main model.

## F

**Fable** — The model tier above Opus, for long, autonomous work. Pick it with `/model fable`.

**Fan-out** — A shell loop that runs `claude -p` once per item, such as per file.

**Fresh-context review** — Review by a session that didn't write the code (the writer/reviewer split).

## G

**Goal (`/goal`)** — A completion condition a separate small model checks against the conversation after each turn.

## H

**Headless mode** — Running Claude Code without the interactive interface, with `claude -p`.

**Hook** — A handler Claude Code runs at a lifecycle event: usually a shell command; also HTTP, an MCP tool, a prompt or an agent.

**House libraries** — Libraries `CLAUDE.md` names for jobs such as retries, so Claude doesn't hand-write them.

## I

**Idempotency** — Repeating a request has the same effect as making it once.

**Impact file** — A committed list of every place that assumes a rule, made before the rule changes.

## J

**Judge** — Whatever grades the work without having built it.

## L

**Locked test** — A test file a deny rule or hook stops Claude from editing during a task.

## M

**Managed settings** — Organization-wide settings that no project or user file can override.

**MCP** — The Model Context Protocol, which connects Claude Code to outside tools and data.

**Mutation check** — Breaking code on purpose to see whether a test fails.

## O

**OpenAPI** — A standard format for describing an HTTP API; Chapter 8's contract.

## P

**Parity suite** — Cases run against the old and new app that must agree.

**Path-scoped rule** — A `.claude/rules/` file with a `paths:` filter; it loads only for matching files.

**Permission mode** — How much Claude does without asking. Chapter 1 has the table.

**Permission rule** — An allow, ask or deny entry in a settings file; deny wins, then ask, then allow.

**Plan mode** — A permission mode in which Claude reads and plans but doesn't edit source files.

**Plugin** — Skills, subagents, hooks and MCP servers bundled to install as one unit.

**PR Steward** — A Claude Ship agent that works on review comments, failing checks and merge conflicts on open pull requests. It doesn't approve or merge.

**Progress file** — A short file a session writes so the next one can pick up the work.

**Prompt injection** — Text Claude reads as data that tries to act as instructions.

## R

**Reference** — Something outside Claude that shows what "right" looks like, such as the old app or the designs. A long run is graded against it.

**`REVIEW.md`** — Review-only rules at the repo root, read by the managed Code Review service and by `/code-review` from the default branch, never from the change under review.

**Reviewer subagent** — A subagent with read-only tools that checks a diff against a spec or checklist.

## S

**Sandbox** — An operating-system boundary on Claude's shell commands; deny rules are only guardrails.

**`/ship`** — Opens a pull request, reviews it with `/code-review`, then watches it and pushes fixes until it's ready. `/steward` starts the watch on an open pull request. You merge.

**Skill** — A `SKILL.md` procedure Claude loads when relevant, or you run as a slash command.

**Slice** — One user outcome built through every layer, small enough to review in under an hour.

**Slice spec** — A one-page definition of a slice. Appendix D has a template.

**`Stop` hook** — A hook that runs when Claude tries to finish; exit code 2 sends it back to work.

**Subagent** — A helper with its own context, tools and instructions that returns only a summary.

## T

**Token** — The unit a model reads and writes; context and cost are measured in it.

**Trust dialog** — The prompt shown on first opening a folder; project allow rules wait for it.

## U

**`ultrathink`** — A word in one prompt that asks for deeper reasoning on that turn only.

## W

**Whole pie** — A whole app or migration built in one long run.

**Worktree** — An extra git checkout on its own branch, so parallel sessions can't collide.
