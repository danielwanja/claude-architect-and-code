# Chapter 12. Scale It to the Team and CI

*One developer with a good setup is fast. A team with eight setups is noisy. This chapter moves the setup into the repo, runs Claude in CI and in parallel, keeps the bill honest, and measures whether any of it helps.*

**You'll set up:** the shared Claude Code files in one reviewed pull request, a headless CI check, the GitHub Actions integration, a `.worktreeinclude`, and a baseline for three team metrics.

An insurance broker's platform team had Claude Code on every laptop and a different setup on each. One person's sessions could deploy; another's couldn't run the emulators. When the director asked whether the team was faster, someone charted lines of code. The line went up, and so did the bug count, because pull requests had grown too big to read.

They reset in one sprint. A shared `CLAUDE.md`, one settings file and three Skills went into the repo through a reviewed pull request. Two developers piloted it on real work. The team stopped counting lines and started tracking cycle time, review rework and escaped defects.

## Commit the setup with the code

A setup that lives on one laptop helps one person. Put the shared parts in the repo, review them like code, and keep personal preferences out:

| File | In git? | What it holds |
| --- | --- | --- |
| `CLAUDE.md` | Commit | Commands, decisions, gotchas |
| `.claude/settings.json` | Commit | Permissions, hooks, sandbox, plugins |
| `.claude/rules/*.md` | Commit | Path-scoped rules |
| `.claude/skills/<name>/SKILL.md` | Commit | Repeatable procedures |
| `.claude/agents/*.md` | Commit | Subagents such as the reviewer |
| `.claude/hooks/*.sh` | Commit | Hook scripts |
| `.mcp.json` | Commit | Project MCP servers |
| `REVIEW.md` | Commit | Review-only rules |
| `.claude/approvals.yml` | Commit | Claude Approvals policy, if you use it |
| `.claude/skills/steward/SKILL.md` | Commit | Instructions for `/ship` watches and PR Steward |
| `CLAUDE.local.md` | Ignore | Personal notes |
| `.claude/settings.local.json` | Ignore | Personal rules and approvals |

Settings combine in a fixed order, highest first: managed, then command-line `--settings`, then local project, then shared project, then user. List keys such as `permissions.allow` merge across files. When a teammate's session behaves differently from yours, run `/status` and read the "Setting sources" line.

A change to `.claude/settings.json` changes what every teammate's Claude may do, and hook scripts run with full user access on every machine. Give those changes a reviewer who knows the permission rules (Chapter 5). Managed settings sit above everything, and no project can loosen them (Chapter 5).

### Whole slices change what people review

When a team ships whole slices (Chapter 6), specialists don't disappear. Their specialty moves from building a layer to reviewing it.

| Role | Split by layer | Whole slices |
| --- | --- | --- |
| Front-end developer | Builds screens to a contract | Owns slices; reviews UI and accessibility |
| Back-end developer | Builds routes and data | Owns slices; reviews API, data and rules |
| Tech lead | Writes the contract between halves | Reviews specs and plans before code |
| QA | Tests after both halves merge | Shapes acceptance criteria and e2e cases |

### Package what several repos share as a plugin

A plugin bundles Skills, agents, hooks and MCP servers into one installable unit. To turn one on for a whole project, commit it in `.claude/settings.json`. This enables Anthropic's security guidance plugin, which checks edits for risky patterns:

```json
{
  "enabledPlugins": {
    "security-guidance@claude-plugins-official": true
  }
}
```

Every enabled plugin adds its descriptions to context, so enable only what you use. For one repo, plain `.claude/` folders are simpler.

**In your repo:** sort every file in the table into git or `.gitignore`, and name the reviewer who approves changes to `.claude/`.

## Run it headless in scripts and CI

`claude -p` runs one task without the interactive interface and exits 0 on success. For scripts and CI, the docs recommend `--bare`. It skips hooks, Skills, plugins, MCP servers, auto memory and `CLAUDE.md`, so every run starts from the same place. It also ignores your claude.ai login: authenticate with `ANTHROPIC_API_KEY` or your cloud provider's credentials.

Here is Acme's nightly check for routes without tests, an excerpt of `.github/workflows/nightly.yml`:

```bash
claude --bare -p "Which routes in apps/api/src/routes lack a test?" \
  --append-system-prompt-file CLAUDE.md \
  --allowedTools "Read,Grep,Glob" \
  --permission-mode dontAsk \
  --max-turns 10 \
  --output-format json \
  --json-schema "$(cat scripts/untested-routes.schema.json)" \
  | jq -e '.structured_output'
```

Each flag earns its place:

- **`--append-system-prompt-file`** brings back the rules `--bare` skipped.
- **`--allowedTools`** grants only reading and searching, in permission-rule syntax.
- **`dontAsk`** denies anything else instead of waiting for an answer.
- **`--max-turns`** caps the run (Chapter 10).
- **`--json-schema`** puts the answer in `structured_output`, which is absent if the run ends without valid output. `jq -e` then exits non-zero, so the job fails instead of passing quietly.

Even without `dontAsk`, a `-p` run starts in Manual mode and denies anything that needs approval. The [headless docs](https://code.claude.com/docs/en/headless) list every output field.

CI is where injection gets dangerous, because nobody watches the run (Chapter 11). A `-p` run shows no trust dialog, so without `--bare` it runs the repo's hooks and `.mcp.json` servers unasked. Use the flags above, and never give one job both untrusted text and a token that can push.

### Add the GitHub Actions integration

The quickest setup is `/install-github-app` inside `claude`, which needs repo admin rights and a signed-in `gh` CLI. It installs the Claude GitHub App, stores the key as a secret, and prepares the workflow in a pull request. Copy the current workflow from the [GitHub Actions docs](https://code.claude.com/docs/en/github-actions); the version tags below will move. This excerpt answers `@claude` in issue comments:

```yaml
name: Claude Code
on:
  issue_comment:
    types: [created]
jobs:
  claude:
    if: contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-latest
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
      actions: read
    steps:
      - uses: actions/checkout@v6
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

With a `prompt` input, the action runs in automation mode instead, for example on a schedule. Four details matter for a team:

- **Who can trigger it.** Only users with write access, by default. Keep that.
- **What it reads.** The root `CLAUDE.md` on every run, so keep it short.
- **What it costs.** Pass `--max-turns` through the `claude_args` input, and set workflow timeouts.
- **What it triggers.** GitHub doesn't run CI on commits made with `GITHUB_TOKEN`. Let the action authenticate as the app so its commits get tested.

### Start runs on a schedule or an event

Claude can't decide to start a run; you, a timer or an event must. The [scheduled tasks docs](https://code.claude.com/docs/en/scheduled-tasks) compare the options:

- **`/loop` in an open session.** It repeats a prompt on an interval, as more turns in that session. Loops expire (Appendix E).
- **Desktop scheduled tasks.** They run from the desktop app while it's open and the computer is awake.
- **Cloud scheduled tasks.** Create one with `/schedule`. It runs in Anthropic's cloud from a fresh clone and needs a claude.ai login. It's a research preview with a minimum interval (Appendix E).
- **GitHub Actions.** A `schedule` trigger plus a `prompt`. Acme's nightly contract test from Chapter 7 runs here.

Unattended runs still need a check, narrow tools, a turn cap and a human sign-off. Cloud tasks push to `claude/`-prefixed branches, so protect `main` with a branch rule they can't bypass.

**In your repo:** add one read-only `claude --bare -p` check to CI with `dontAsk` and `--max-turns`, and fail the job when `structured_output` is missing.

### Or let Claude Ship run the pull request agents

If your team is on a Team or Enterprise plan and uses GitHub, [Claude Ship](https://code.claude.com/docs/en/claude-ship) gives you three managed agents instead of workflows you maintain:

| Agent | What it does | Status |
| --- | --- | --- |
| Code Review | Reviews every pull request against `CLAUDE.md` and `REVIEW.md`, and posts inline findings | Generally available |
| PR Steward | Works on review comments, failing checks and merge conflicts in a cloud session, and pushes fixes | Public beta |
| Claude Approvals | A check that reports who still has to approve, from a policy in `.claude/approvals.yml`, and can let Claude approve where the policy allows | Public beta |

They bill to the organization's usage credits, not to each developer's plan, and they aren't available with zero data retention or the HIPAA configuration. PR Steward is designed never to approve or merge, so branch protection still decides what merges.

Turn them on in the same order as the rest of this chapter. Code Review first. PR Steward next, with the team's watch instructions committed in `.claude/skills/steward/SKILL.md`. Claude Approvals last, in observe mode for a few weeks, so the team sees what the policy would decide before it decides anything (Chapter 11). Developers who aren't on Claude Ship get the same loop from their own session with `/ship`.

## Run parallel work in worktrees

Two sessions editing one checkout make a mess neither can see. A git worktree gives each session its own checkout of the same repo, on its own branch:

```bash
claude --worktree bulk-approve
claude --worktree finance-approval
claude --worktree "#1234"   # branch from pull request 1234
```

Each lands in `.claude/worktrees/<name>/` on a branch named `worktree-<name>`, so add `.claude/worktrees/` to `.gitignore`. A worktree is a fresh checkout, so set it up:

1. **Install dependencies.** Put the install command in `CLAUDE.md`, so Claude runs it in every new checkout.
2. **Copy the ignored files the tests need.** List them in `.worktreeinclude` at the repo root, in gitignore syntax.
3. **Keep that list small.** It copies rather than links, so never list `node_modules`. For large directories, use the `worktree.symlinkDirectories` setting.
4. **Watch fixed ports.** Servers and emulators on fixed ports clash across worktrees. Run those suites one at a time.

Acme's `.worktreeinclude` has one line, an emulator-only file that's safe to copy:

```text
apps/api/.secret.local
```

When you exit, Claude Code removes a clean, unnamed worktree and asks about any other. A `claude -p --worktree` run never cleans up, so remove it with `git worktree remove`. Subagents get their own worktree with `isolation: worktree` in their frontmatter, and `/batch` splits one change across worktrees (Chapter 10).

The real limit is review: run only as many sessions as you can review well. The [worktrees docs](https://code.claude.com/docs/en/worktrees) cover the rest.

**In your repo:** create a `.worktreeinclude` with the ignored files your tests need, then start two worktrees and run your fast tests in both.

## Spend where it pays

Anthropic's best-practices guide says to leave the defaults alone until a task costs too much, then run `/usage` to see where it went. On paid plans it breaks usage down by Skill, subagent, plugin and MCP server, and it flags patterns such as frequent cache misses.

Every request resends the conversation, so most fixes avoid paying for history you don't need:

- **`/clear` between unrelated tasks.** It's free. `/clear <name>` names the session you're leaving, so you can resume it.
- **`/compact` with a focus,** such as `/compact keep the API changes and the test commands`. On a long session, compacting is itself a big request.
- **Mind the cache.** A warm prompt cache makes resent history cheaper. An idle long session may be compacted before the cache expires (Appendix E).
- **Watch background work.** A `/loop`, a goal's check after every turn, and subagents keep spending while you aren't typing.
- **Price your subagents.** Subagents buy parallelism and quiet logs for extra tokens (Chapter 3). Give simple custom ones `model: haiku`.
- **Steer with effort before you change the model** (Chapter 1). If you pay through the API or a cloud provider, watch `/usage` and use Sonnet for routine work.

The [costs docs](https://code.claude.com/docs/en/costs) cover the rest.

### Run through your cloud provider

Claude Code can also run through a cloud provider, where some features differ; the docs' provider pages, such as [Agent Platform](https://code.claude.com/docs/en/google-vertex-ai), cover setup.

**In your repo:** run `/usage` at the end of your next long task, and fix the biggest line item it shows.

## Measure cycle time, rework and escaped defects

Never measure lines of code; the count rewards the bloat you want to avoid. Measure what the business feels:

- **Cycle time.** From a change's first commit to that change running in production.
- **Review rework.** How often reviewers send a pull request back. A rising number means slices are too big or context is missing.
- **Escaped defects.** Bugs found after merge, traced to the pull request that caused them. This tells you whether the speed is real.

Take a baseline first. Then change one thing at a time, such as a new hook, and watch the three numbers. Track them for the team, not per person; a leaderboard teaches people to game the metric.

Pull request size is an early signal: if a typical one can't be reviewed in under an hour, rework will follow.

**In your repo:** pull last month's cycle time and rework from your git host, and write them down as the baseline.

## Roll it out in four steps

Don't switch a whole team on at once:

1. **Pilot.** Two or three developers each ship one real slice with Claude Code. Each notes every correction they gave Claude twice: a candidate `CLAUDE.md` line or hook.
2. **Shared config.** Merge `CLAUDE.md`, settings, Skills, the reviewer, `.mcp.json` and `REVIEW.md` in one pull request the whole team reviews. Turn on the sandbox. Run `/eval-builder` once on your history, so `REVIEW.md` starts from bugs you really shipped (Chapter 11).
3. **Review norms.** Agree on Chapter 11's rules. A fresh reviewer sees every change, Appendix A is the bar, specialists review their layer, and a human merges.
4. **Retro.** After a month, compare the three numbers with the baseline. Cut `CLAUDE.md` lines that don't change behavior, and turn repeated violations into hooks. Then widen the rollout, and repeat each quarter. A monorepo needs a little more scoping; the [large codebase guide](https://code.claude.com/docs/en/large-codebases) covers nested `CLAUDE.md` files, sparse worktrees and per-package Skills.

Use it when a pull request touches `.claude/`, `.mcp.json` or `CLAUDE.md`:

```text
# Prompt
Review this branch's changes to .claude/, .mcp.json and CLAUDE.md
against main. Don't edit anything. List every change that widens
what Claude may do: a new allow rule, a removed deny or ask rule, a
new hook or MCP server, or a side-effect Skill Claude can start on
its own. Quote each line and say what it now allows.
```

Expect the setup to age. Anthropic's article on harness design notes that each part of a harness encodes an assumption that goes stale. In each retro, run `/doctor prompt-audit`, which flags instructions written for older models, stale file references and contradictions.

Use it right after `/doctor prompt-audit`, in the same session:

```text
# Prompt
Using the prompt-audit findings above, propose cuts to CLAUDE.md.
For each flagged line, and any line you could learn from the code,
say cut or rewrite, and why in one sentence. Then name one rule or
hook we could remove as a trial. Don't edit any file yet.
```

**In your repo:** run both prompts on your current setup, and remove one line or hook as a trial for the next sprint.

## Checklist for your repo

- [ ] Commit the shared setup (`CLAUDE.md`, settings, rules, Skills, agents, hooks, `.mcp.json`); git-ignore the local files.
- [ ] Review changes to Claude Code config like production code; hooks run with full user access.
- [ ] In CI, use `claude -p --bare` (with an API key or provider credentials), pass context explicitly, pre-approve narrowly, use `dontAsk`, and cap turns.
- [ ] Never give one job both untrusted input and a token that can push.
- [ ] Protect `main` with a branch rule that scheduled tasks, `/ship` watches and PR Steward can't bypass.
- [ ] Check `/usage` when a task costs more than it should.
- [ ] Measure cycle time, review rework and escaped defects, not lines of code.

## Try it

1. **On your own repo:** put every Claude Code file you've created into one pull request. Have a fresh session review it with the "widens what Claude may do" prompt, and have a teammate review it too.
2. **On Acme Expenses:** run the headless routes-without-tests check locally (it needs an API key). Then remove `--append-system-prompt-file` and compare the answers.
3. **On Acme Expenses:** start two worktrees, one for bulk approval and one for the Finance rule. Run `npm test` in both, then `npm run test:emu` in one at a time.

## Remember

> **Put the setup in the repo, and judge it by outcomes, not output.**
>
> - Shared config, reviewed like code, makes every session start the same way.
> - CI runs get bare context, narrow tools and a turn cap.
> - Cycle time, rework and escaped defects tell you if it works.
>
> *From The Principles:* Configure the team, not just the tool; Change one thing and measure it.

