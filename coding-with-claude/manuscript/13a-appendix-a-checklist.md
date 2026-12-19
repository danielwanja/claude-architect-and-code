# Appendix A. The Claude Code Checklist

This checklist works on any repo. Each line is one action, and each chapter's "Checklist for your repo" copies its items from here, word for word. Copy it into your repo, for example as `docs/claude-code-checklist.md`, and point a reviewer at it. The tear-out page at the back holds the twenty items to keep by your keyboard.

The italic tag names the source: *see*, *check*, *enforce*, *default*, *steer*, *run* and *stop* are sections of Anthropic's best-practices guide; *docs* is another docs page; *book* is this book's own practice.

## Before you start (once, on your machine)

- [ ] Install Claude Code, and update it when the docs say a feature needs a newer version. *(docs)*
- [ ] Install and sign in to the CLIs Claude will use, such as `gh` and your cloud CLI. *(see)*
- [ ] Install a code intelligence plugin if you work in a typed language. *(see)*
- [ ] Know how to switch permission modes: `Shift+Tab` in a session, or `--permission-mode` at launch. *(default)*
- [ ] Start on the Opus tier; use Sonnet or Haiku for narrow, cheap work such as simple subagents. *(book)*
- [ ] Keep personal preferences in `~/.claude/CLAUDE.md` or `CLAUDE.local.md`, never in the shared file. *(see)*
- [ ] Skim the docs' "What you can stop doing" table, and drop the old habits it lists. *(stop)*

## Set up the repo (once per repo, reviewed like code)

- [ ] Run `/init`, then delete every line Claude could learn by reading the code. *(see)*
- [ ] List the exact commands: install, build, test, one test file, typecheck, lint. *(see)*
- [ ] Add the decisions, gotchas and misleading code that the repo doesn't reveal. *(see)*
- [ ] Leave out architecture, file layout and style your linter already enforces. *(stop)*
- [ ] Keep `CLAUDE.md` short, and run `/context` to confirm it loaded. *(see)*
- [ ] Move rules for one area into `.claude/rules/` with a `paths:` filter. *(see)*
- [ ] Turn repeatable procedures into Skills; add `disable-model-invocation: true` to side-effect Skills so only you can start them. *(see)*
- [ ] Commit `.claude/settings.json`: allow the inner loop, ask before push or install, deny secrets and deploys. *(enforce)*
- [ ] Gate "done" with a `Stop` hook that runs your fastest check. *(check)*
- [ ] Block edits to files that must never change with a deny rule or a `PreToolUse` hook. *(enforce)*
- [ ] Turn on the sandbox (macOS, Linux, WSL2) before security-sensitive work; deny rules alone aren't a boundary. *(enforce)*
- [ ] Prefer a CLI to an MCP server; commit only servers you trust; disable the rest in `/mcp`. *(see)*
- [ ] Keep the enforced set small: a hook only for a rule with zero exceptions. *(enforce)*
- [ ] If the auto-mode classifier keeps blocking routine work, add your trusted setup to `autoMode.environment` in `~/.claude/settings.json` (or run `/auto-mode-setup`), keeping `"$defaults"`. *(default)*

## Every task

- [ ] Start clean: `/clear` between unrelated tasks, and name sessions you'll come back to. *(default)*
- [ ] Explore unfamiliar code in plan mode before you ask for changes. *(docs)*
- [ ] If the diff fits in one sentence, skip the plan; otherwise read and edit the plan first. *(docs)*
- [ ] If the ask is fuzzy, have Claude interview you and write a spec, then build in a fresh session. *(see)*
- [ ] Name the files, the constraints, the edge cases and the command that proves done. *(see)*
- [ ] Say which approach you prefer, and say "be ambitious" when you want the fuller version. *(see)*
- [ ] Hand over what you have: `@` a file, paste a screenshot, pipe error output into `claude -p` or run the command with `!` in the session. *(see)*
- [ ] Put an outside API's spec and notes in the repo before Claude writes a client for it. *(see)*
- [ ] For an API others call, commit the contract before any route, and add a test that fails when code and contract drift. *(book)*
- [ ] For a bug, have Claude write a failing test that reproduces it before the fix. *(see)*
- [ ] Write and lock the tests first when the tests are the spec. *(book)*
- [ ] Before you change a shared rule, map every place that assumes it, and commit the list. *(book)*
- [ ] In a migration, list every intended behavior change before you make it. *(book)*
- [ ] Raise effort for easy-to-miss cases; lower it for quick back-and-forth. *(default)*
- [ ] Watch the first minute, and press `Esc` at the first wrong turn. *(steer)*
- [ ] After two failed corrections, `/clear` and write one better prompt. *(steer)*
- [ ] Build in small steps, and commit after each green step; git is the real undo. *(steer)*
- [ ] Keep each change to one user outcome that a reviewer can read in under an hour. *(book)*
- [ ] Ask for evidence: the command and its output, not "tests pass". *(check)*
- [ ] Run `/verify` on app changes, so Claude runs the app and looks at the result. *(check)*
- [ ] Turn any correction you've given twice into a `CLAUDE.md` line, or a hook if it can't bend. *(see)*

## Before you merge

- [ ] Run the full check suite once, from the top. *(check)*
- [ ] Review in a fresh context: `/code-review` for bugs, plus a read-only reviewer subagent pointed at the spec. *(check)*
- [ ] Ask the reviewer for correctness gaps and to skip style; judge each finding yourself. *(check)*
- [ ] Read test changes first; treat any changed expected value as a behavior change. *(book)*
- [ ] Check for files outside scope, invented APIs, swallowed errors, duplicated logic and new dependencies. *(book)*
- [ ] Check that access checks are no looser than before. *(book)*
- [ ] Check the PR description against the diff, not only the commits. *(book)*
- [ ] Make sure no secret appears in code, tests, fixtures, logs or prompts. *(enforce)*
- [ ] Let `/ship` or `/steward` work on checks and comments until the pull request is ready, if you use them. *(docs)*
- [ ] Have a named human approve and merge; branch protection has the last word. *(enforce)*

## Before a run goes unattended

- [ ] Write down what done looks like: a spec, failing tests, or a `/goal` stated as evidence. *(run)*
- [ ] Make sure it can check itself: tests, a `Stop` hook, a review step. *(run)*
- [ ] Limit its reach: a worktree, deny rules, `dontAsk` with `--allowedTools`, the sandbox, one branch. *(run)*
- [ ] Give it a stop: `--max-turns` or `--max-budget-usd` on `claude -p`, a turn clause in `/goal`, or an account spend limit. *(run)*
- [ ] Send the result to a PR or a report, and have a person sign off. *(run)*
- [ ] Try a fan-out on two or three items before the full list. *(run)*
- [ ] Watch the first few runs of anything new before you trust it. *(run)*

## Team and CI

- [ ] Commit the shared setup (`CLAUDE.md`, settings, rules, Skills, agents, hooks, `.mcp.json`); git-ignore the local files. *(enforce)*
- [ ] Review changes to Claude Code config like production code; hooks run with full user access. *(enforce)*
- [ ] In CI, use `claude -p --bare` (with an API key or provider credentials), pass context explicitly, pre-approve narrowly, use `dontAsk`, and cap turns. *(run)*
- [ ] Never give one job both untrusted input and a token that can push. *(book)*
- [ ] Put organization-wide policy in managed settings. *(enforce)*
- [ ] Protect `main` with a branch rule that scheduled tasks, `/ship` watches and PR Steward can't bypass. *(run)*
- [ ] Check `/usage` when a task costs more than it should. *(default)*
- [ ] Measure cycle time, review rework and escaped defects, not lines of code. *(book)*
- [ ] Each quarter, try removing one rule or hook, and re-read "What you can stop doing". *(stop)*

Treat an unchecked box as a question, not a failure. When the same box keeps catching problems, move the check earlier: into `CLAUDE.md`, the reviewer or a hook.
