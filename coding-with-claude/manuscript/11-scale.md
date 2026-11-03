# Chapter 11. Scale It to the Team

*One developer with a good setup is fast. A team with eight different setups is noisy. This chapter moves Acme's Claude Code configuration into the repo and runs Claude in CI, in parallel and on Google Cloud. Then it shows you how to measure whether any of it helps.*

An insurance broker's platform team, eight developers, had Claude Code on every laptop. Two people used it all day. Three used it for tests. The rest tried it once. Each had their own permissions, their own prompts and their own private notes about what worked. One developer's sessions could deploy; another's couldn't run the emulators.

When their director asked whether the team was faster, someone pulled lines of code from git. The chart went up and to the right. So did the bug count. Pull requests had grown so large that reviewers skimmed them, and two regressions reached customers in one month.

They reset in a single sprint. One `CLAUDE.md`, one settings file and three Skills went into the repo through a reviewed pull request. Two developers ran a pilot on real work. The team stopped counting lines and started tracking how long a change took to reach production, how often reviewers sent it back, and how many bugs escaped. Those numbers told a more honest story, and they gave the team something to improve.

## Commit the setup with the code

Your Claude Code setup is part of the codebase. If it lives on one laptop, it helps one person. Put the shared parts in the repo, review changes to them like code, and keep personal preferences out:

| File | In git? | What it holds |
| ---------------------- | ---- | -------------- |
| `CLAUDE.md` | Commit | Commands, rules, conventions |
| `.claude/settings.json` | Commit | Permissions, hooks, sandbox, plugins |
| `.claude/skills/<name>/SKILL.md` | Commit | Repeatable procedures |
| `.claude/agents/*.md` | Commit | Subagents such as the reviewer |
| `.claude/hooks/*.sh` | Commit | Hook scripts |
| `.mcp.json` | Commit | Firebase and Playwright MCP servers |
| `REVIEW.md` | Commit | Review-only rules |
| `CLAUDE.local.md` | Ignore | Personal notes |
| `.claude/settings.local.json` | Ignore | Personal rules and approvals |

Settings combine in a fixed order, highest first: managed settings, then command-line `--settings`, then project local, then shared project, then user. List keys such as `permissions.allow` merge across files instead of replacing each other. Run `/status` and read the "Setting sources" line when a teammate's session behaves differently from yours.

A change to `.claude/settings.json` changes what every teammate's Claude may do. Give it a reviewer who understands the permission rules from Chapter 10. The same goes for hook scripts, which run with full user access on every machine.

Larger organizations can go one level up. Managed settings arrive through a `managed-settings.json` file, device management, or the claude.ai admin console, and they win over everything else. Admins use keys such as `permissions.disableBypassPermissionsMode`, `allowManagedPermissionRulesOnly` and `availableModels` to set limits no project can loosen.

### Package what several repos share as a plugin

A plugin is a directory of Skills, agents, hooks and MCP servers that Claude Code installs and loads as one unit. Its manifest lives at `.claude-plugin/plugin.json`, and its Skills are namespaced, as in `/my-plugin:review`. A marketplace is a repo with a `.claude-plugin/marketplace.json` catalog. You install from one with `/plugin install name@marketplace`.

To enable a plugin for everyone on a project, commit it in `.claude/settings.json`. This turns on Anthropic's security guidance plugin, which checks edits for risky patterns:

```json
{
  "enabledPlugins": {
    "security-guidance@claude-plugins-official": true
  }
}
```

Every enabled plugin adds its Skill and agent names and descriptions to context on every turn, so enable what you use. For a single repo, plain `.claude/` folders are simpler. Reach for a plugin when three repos want the same `add-endpoint` Skill and reviewer.

## Run it headless in scripts and CI

`claude -p` (or `--print`) runs one task without the interactive interface. It exits 0 on success and non-zero on failure, so it fits in scripts. For scripted and CI runs, the docs recommend `--bare`. It skips auto-discovery of hooks, Skills, plugins, MCP servers, auto memory and `CLAUDE.md`, so every run starts from the same place. You pass back in only what you need, and you authenticate with `ANTHROPIC_API_KEY` or cloud credentials.

Here is a nightly Acme check that looks for routes without tests and returns structured JSON:

```bash
claude --bare -p "Which routes in apps/api/src/routes lack a test?" \
  --append-system-prompt-file CLAUDE.md \
  --allowedTools "Read,Grep,Glob" \
  --permission-mode dontAsk \
  --max-turns 10 \
  --output-format json \
  --json-schema "$(cat scripts/untested-routes.schema.json)" \
  | jq '.structured_output'
```

Each flag earns its place. `--append-system-prompt-file` brings the project rules back after `--bare` skipped them. `--allowedTools` uses permission-rule syntax and grants only reading and searching. `dontAsk` denies anything else instead of waiting for a prompt that will never be answered. `--max-turns` caps the run, and `--max-budget-usd` can cap spend. With `--json-schema`, the answer lands in `structured_output`. That field is absent when the run ends without valid output, so check for it before you trust the result.

Recent versions start `-p` runs in Manual mode when nothing else sets a mode, and they deny any call that needs approval. That is a safe default. Keep it, and allow tools explicitly. If you use `--output-format stream-json`, the docs suggest failing CI when the init event reports `plugin_errors` or `mcp_server_errors`. See the [headless docs](https://code.claude.com/docs/en/headless) for every output field.

### Add the GitHub Actions integration

The quickest setup is `/install-github-app` inside `claude`. It needs repo admin rights on github.com and an authenticated `gh` CLI. It installs the Claude GitHub App, stores an API key or OAuth token as a repo secret, and prepares a pull request with the workflow files for you to create and merge. The minimal workflow it is based on responds to `@claude` in comments:

```yaml
name: Claude Code
on:
  issue_comment:
    types: [created]
  pull_request_review_comment:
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
        with:
          fetch-depth: 1
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

With no `prompt` input, the action runs in interactive mode and answers `@claude` mentions. With a `prompt`, it runs in automation mode, for example on a schedule. `id-token: write` is required for the action's default GitHub App authentication, and `actions: read` lets Claude read CI results.

Four details matter for a team:

- **Who can trigger it.** By default, only users with write access. Bots are rejected unless you list them in `allowed_bots`.
- **What it reads.** Claude reads the root `CLAUDE.md` on every run, which is one more reason to keep it short.
- **What it costs.** Pass `--max-turns` through the `claude_args` input, and set workflow timeouts and concurrency limits.
- **What it triggers.** GitHub doesn't run CI on commits made with `GITHUB_TOKEN`. Let the action authenticate as the app so its commits get tested.

The docs also publish a pull request review workflow built on the `code-review` plugin, which posts inline comments. Fork pull requests on public repos get no secrets, so they aren't reviewed. The [GitHub Actions docs](https://code.claude.com/docs/en/github-actions) have both workflows in full.

### Start runs on a schedule or an event

Once a run is going, Claude carries it through. What it can't do is decide to start. Something has to: you, a timer, or an event such as a new pull request. You have four ways. The [scheduled tasks docs](https://code.claude.com/docs/en/scheduled-tasks) compare the first three and point to GitHub Actions for CI:

- **`/loop` in an open session.** `/loop 15m check CI on this branch and fix it if it's red` repeats a prompt on an interval. It runs only while the session is open, each run is another turn in that session, and a recurring loop expires after seven days.
- **Desktop scheduled tasks.** These run on your machine from the desktop app, with your local files and tools. They fire only while the app is open and the computer is awake.
- **Cloud scheduled tasks** (formerly routines). Create one with `/schedule` or at `claude.ai/code/routines`. It runs on Anthropic's cloud from a fresh clone, on a schedule, an API call or a GitHub event, and keeps going with your laptop closed. It needs a claude.ai login on a Pro, Max, Team or Enterprise plan, not an API key or a cloud provider. It's a research preview, and the shortest interval is one hour.
- **GitHub Actions.** A `schedule` trigger with a cron line, plus a `prompt` input, runs the action in automation mode. Acme's nightly contract test from Chapter 5 fits here, and so does the routes-without-tests check above.

Acme bills through Agent Platform (below), so its scheduled work runs in GitHub Actions. Whichever you use, the earlier rules apply more, not less: a check to pass, narrow tools, a turn cap, and a human who approves the result. Cloud tasks push to `claude/`-prefixed branches, so protect `main` with a branch rule they can't bypass. Watch the first few runs of anything new before you trust it unattended.

## Run parallel work in worktrees

One checkout can hold one task at a time. Two sessions editing the same files make a mess that neither can see. Git worktrees give each session its own checkout of the same repo, on its own branch:

```bash
claude --worktree bulk-approve
claude --worktree finance-approval
claude --worktree "#1234"   # branch from pull request 1234
```

Each one lands in `.claude/worktrees/<name>/` on a branch named `worktree-<name>`. Add `.claude/worktrees/` to `.gitignore`. New worktrees branch from the remote default branch unless you set `worktree.baseRef` to `"head"`.

A worktree is a fresh checkout, so run `npm install` in it. Git-ignored files don't come along either. A `.worktreeinclude` file at the project root, in gitignore syntax, lists the ones to copy:

```text
apps/api/.secret.local
```

That file holds emulator-only values, so copying it is safe. Don't list real credentials. Also watch the emulators: two worktrees running the Firebase Local Emulator Suite at once compete for the same default ports. Run the emulator suites one at a time, or give each worktree its own ports.

When you exit, Claude Code removes a clean, unnamed worktree automatically and asks about one with work in it. Headless runs don't clean up, so remove those with `git worktree remove`. Subagents can work in their own worktree with `isolation: worktree` in their frontmatter. The bundled `/batch` command splits a large change across 5 to 30 subagents, each in its own worktree.

The real limit is you. Every parallel session produces a diff someone must review. Run as many as you can review well, and no more. The [worktrees docs](https://code.claude.com/docs/en/worktrees) cover the rest.

## Run on Google Cloud and watch the bill

Acme already lives on Google Cloud, so the team runs Claude Code through Google Cloud's Agent Platform (formerly Vertex AI). Usage then bills to a Google Cloud project, and access follows IAM. The environment variables and menus still say "Vertex."

The interactive route is to run `claude` and choose the third-party platform option for Google Vertex AI. Rerun it later with `/setup-vertex`. The manual route, for CI or scripted setup:

```bash
gcloud config set project acme-claude
gcloud services enable aiplatform.googleapis.com

export CLAUDE_CODE_USE_VERTEX=1
export CLOUD_ML_REGION=global
export ANTHROPIC_VERTEX_PROJECT_ID=acme-claude
```

Before that works, you need four things:

1. Model access, requested in Model Garden. The docs say approval may take 24 to 48 hours.
2. The `roles/aiplatform.user` role for each developer or service account.
3. Application Default Credentials, for example from `gcloud auth application-default login`.
4. A dedicated Google Cloud project for Claude Code, which the docs recommend so costs are easy to track.

Pin the models so everyone gets the same ones. Set `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL` and `ANTHROPIC_DEFAULT_HAIKU_MODEL` to the model IDs you enabled in Model Garden. The docs warn that an unpinned deployment on recent versions bills at Opus rates, so set `ANTHROPIC_MODEL` if you want Sonnet as the default. Confirm with `/status`, which should report `API provider: Google Vertex AI`.

Two features differ on this platform. Ultrareview isn't available. The managed Code Review service still needs a Claude Team or Enterprise organization and bills through Anthropic. In GitHub Actions, the action takes `use_vertex: "true"` and authenticates with Workload Identity Federation and a service account that has only `roles/aiplatform.user`. Read the [Agent Platform setup page](https://code.claude.com/docs/en/google-vertex-ai) before you wire up CI.

### Spend the expensive model where it pays

`/usage` shows session cost, plan usage limits and activity stats (`/cost` is an alias). API users see token cost; subscribers see plan usage bars. Headless JSON output includes `total_cost_usd`, which the docs describe as a client-side estimate. For a rough budget, Anthropic's costs page reports that enterprise deployments average around $13 per developer per active day. They also report $150 to $250 per developer per month, with 90% of users below $30 per active day.

Model choice is the biggest lever. Anthropic's costs guidance says Sonnet handles most coding tasks well and costs less than Opus. Save Opus for complex architecture and multi-step reasoning. Haiku suits simple subagent tasks:

| Task on Acme | Model | Why |
| ---------------- | -------- | ----------------- |
| Endpoints, tests, UI states | Sonnet | Handles most coding well for less |
| Slice plans, rule changes | Opus or `opusplan` | Stronger reasoning where mistakes spread |
| Search and log summaries in subagents | Haiku | Cheap and fast for narrow jobs |
| Review of a finished slice | Opus | A larger model for the final check |

`opusplan` uses Opus in plan mode and Sonnet to execute. Anthropic's write-up on large code migrations takes the same line: smaller models implement and larger ones review. Check `/model` for the current options. The other levers are habits. Run `/clear` between tasks and keep `CLAUDE.md` short. Move rarely used knowledge into Skills, and prefer CLI tools such as `gh` over extra MCP servers. Remember that every subagent spends tokens of its own: give simple ones Haiku, ask for short summaries, and check `/usage` to see which ones earn their cost. The [costs docs](https://code.claude.com/docs/en/costs) list them all.

## Measure cycle time, rework and escaped defects

Never measure lines of code. Claude writes a lot of them, and the count rewards exactly the bloat you want to avoid. Measure what the business feels instead:

- **Cycle time.** The time from the first commit on a change to that change running in production. Your git host and deploy logs already have it.
- **Review rework.** How often reviewers send a pull request back, or how many commits land after the first review. A rising number means slices are too big or context is missing.
- **Escaped defects.** Bugs found after merge, traced back to the pull request that caused them. This tells you whether the speed is real.

Take a baseline from the weeks before you change anything. Then change one thing at a time, such as the reviewer subagent or a new hook, and watch the three numbers move. Track them for the team, not per person. A leaderboard teaches people to game the metric, and it hides the shared config that actually made the difference.

Pull request size is a useful early signal. If the median pull request can't be reviewed in under an hour, rework and escaped defects will follow. `/insights` produces a report on your own working patterns, which is good material for a personal retro.

## Roll it out in four steps

Don't switch a whole team on at once. Roll out in four steps, and let each step produce the input for the next:

1. **Pilot.** Two or three developers each ship one real slice with Claude Code over two weeks. Record the baseline first. Ask pilots to note every correction they had to give Claude twice; each one is a candidate `CLAUDE.md` line or hook.
2. **Shared config.** Merge `CLAUDE.md`, `.claude/settings.json`, the Skills, the reviewer agent, `.mcp.json` and `REVIEW.md` through one pull request the whole team reviews. Turn on the sandbox. Add managed settings if your organization uses them.
3. **Review norms.** Agree on the rules from Chapter 10. A fresh session or the reviewer subagent reviews every change. The Appendix D checklist is the bar. Specialists review their layer, and a human merges.
4. **Retro.** After a month, compare cycle time, rework and escaped defects against the baseline. Cut `CLAUDE.md` lines that don't change behavior. Turn repeated violations into hooks. Then widen the rollout, and repeat the retro every quarter.

Expect the setup to age. Anthropic's article on harness design notes that every component of a harness encodes an assumption that goes stale as models improve. In each retro, try removing one rule or hook and see whether anything breaks. If nothing does, leave it out.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Commit CLAUDE.md, settings, Skills, agents, hooks and `.mcp.json`. | Leave the team's setup scattered across personal files. |
| Review changes to Claude Code config like production code. | Merge a settings change nobody read. |
| Use `--bare`, narrow `--allowedTools` and `dontAsk` in CI. | Let a CI run discover whatever config the checkout contains. |
| Give each parallel session its own worktree. | Run two sessions in one checkout. |
| Pin models and use a dedicated project on Agent Platform. | Leave a cloud deployment unpinned and find out on the bill. |
| Measure cycle time, review rework and escaped defects. | Measure lines of code or per-developer output. |
| Pilot, share the config, agree review norms, then retro. | Switch the whole team on in one day. |

## Try it on Acme Expenses

1. Move every Claude Code file you created in earlier chapters into one pull request. Ask a teammate, or a fresh session, to review only that pull request against the table in this chapter.
2. Run the headless "routes without tests" check locally with `--bare` and a small JSON schema. Then remove `--append-system-prompt-file` and compare the answers.
3. Start two worktrees, one for bulk approval and one for the Finance rule. Install dependencies in each and run `npm test` in both. Then run `npm run test:emu` in one at a time.
4. Pull the last month of merged pull requests and write down the median cycle time and the number of rework rounds. That is your baseline.

## Remember

> **Put the setup in the repo, and judge it by outcomes, not output.**
>
> - Shared config, reviewed like code, makes every session start the same way.
> - CI runs get bare context, narrow tools and a turn cap.
> - Cycle time, rework and escaped defects tell you if it works.
>
> *From The Principles:* Configure the team, not just the tool; Change one thing and measure it.
