# Chapter 10. Ship the Whole Pie

*Chapter 6 shipped one slice at a time. This chapter covers the other end: handing Claude a whole application or migration in one run, with a brief it can't misread, a run that can't wander or quit early, a judge that isn't the builder, and a result you land as slices.*

**You'll set up:** a brief file, a features list, a `/goal` condition, a capped headless run in a worktree, and a re-inject hook for runs that span sessions.

Two developers at a small chain of dog-grooming salons had a Friday and a folder of screenshots for a booking tool. Instead of six slice specs, they wrote one page: what done looked like, how to check it, what was out, and what Claude must not touch. They started the run on a fresh branch, watched the first minute, and went to lunch.

When they came back, the app ran. Its waiting list used an approach neither would have picked, and it was better. It had also grown a settings page nobody asked for. They kept the first, deleted the second, and spent the afternoon turning one huge branch into four reviewable pull requests.

## When to use this playbook

Claude keeps going without you when it has a check that comes back pass or fail. For a whole application, you need a reference: something outside Claude that shows what "right" looks like for every part. In a migration, the old app is the reference (Chapter 9); for a new app, the designs are.

Anthropic's write-up on [building a C compiler with parallel Claudes](https://www.anthropic.com/research/building-c-compiler) adds that the verifier must be nearly perfect, or Claude solves the wrong problem.

Don't go big when:

- **There's no way to check.** The run ends when the work merely looks finished.
- **The goal is unclear.** Have Claude interview you and write the spec (Chapter 2).
- **The code is production-critical.** Auth, access rules and money get reviewed slice by slice.
- **Other teams depend on it.** A reshaped shared contract breaks callers who weren't there.

A useful test: go big only when you could throw the result away and lose nothing but tokens and an afternoon.

## The moves at a glance

1. Write a brief that front-loads everything Claude can't guess.
2. Seal the run in a worktree, with permissions for unattended work.
3. Read its first turn before the long part starts.
4. Set the goal, and cap the run from outside.
5. Grade it with a judge that didn't build it.
6. Land the result as slices.

## Front-load the brief: end state, validation, scope, guardrails

In a long run, nobody corrects a missing fact; Anthropic's guide warns that an overnight run can build all night on one wrong assumption. So everything Claude can't find in the repo goes into a file first. This book calls it the brief. Its parts answer the five questions the guide's "Let Claude run without you" section asks:

| The guide asks | The brief answers with |
| --- | --- |
| Does it know what done looks like? | **End state:** "matches the designs," not "a nice dashboard" |
| Can it check its own work? | **Validation:** the exact commands, tests and totals |
| What's it allowed to touch? | **Scope limits and guardrails:** what's out; what must not change |
| What stops it? | **A cap:** turns or spend |
| Where does the result go, and who signs off? | **A sign-off:** a report, a branch, a person |

Acme's run builds a Finance dashboard from three designs. Its brief, in excerpt (Appendix D has the template):

```markdown
# Brief: Finance dashboard (excerpt)
## End state
A /finance area for Finance users that matches docs/designs/finance/:
- report.png and report-empty.png: spend by category for one month,
  approved and exported expenses only, in USD from amountBase.
## Validation
- npm run typecheck, lint, test, test:emu and test:e2e exit 0.
- Report totals equal the seeded expenses to the cent, per category.
## Scope limits
Out: charts beyond the designs, date ranges, scheduled or emailed
reports, PDF, editing expenses, any change to manager approval.
## Guardrails
- Money is integer cents. Sum amountBase, never amount.
- Don't edit packages/shared/src/rules or any existing test.
## Cap and sign-off
Stop after 150 turns. Never push, deploy or touch main. Finish with
docs/briefs/finance-dashboard.report.md: what you built, what you
assumed, what differs from the designs. A human reviews the branch.
```

Every line replaces a guess, and scope limits matter most: a run with spare time builds next quarter's feature. A plan-mode pass over the brief is still worth it, but the brief carries the weight. A file survives compaction, and the reviewer reads what the builder read.

Use it when the brief is written and you want its holes found first:

```text
# Prompt
Read docs/briefs/finance-dashboard.md and the designs it lists.
Don't write any code. List every question you would have to guess
the answer to before building this, the most expensive guess first.
```

**In your repo:** write a six-part brief for one job that has a reference to check against, and run the open-questions prompt on it.

## Set up the run so it can't wander and won't stop early

A long run needs a sealed room, a way to keep going and a way to stop. Set them up in order.

### Step 1. Give it its own worktree

Start with `claude -w finance-dashboard`, a separate checkout on the branch `worktree-finance-dashboard`. Give each session its own worktree (Chapter 12).

### Step 2. Pick permissions for unattended work

Manual mode stalls at the first approval. Auto mode skips routine prompts, and a classifier blocks what a person would stop. Deny rules and hooks still apply first.

Auto mode allows pushes by default, so keep a deny or ask rule on `git push`. If the classifier keeps stopping routine steps, describe your trusted setup to auto mode (Chapter 5).

Consider the top tier for this run. A whole-app run is the kind of work the Fable models are built for: long, autonomous, and mostly spent investigating and verifying. Start it with `claude --model fable`. Hand it the brief's outcome, not a list of steps, and keep the verifier: Fable needs fewer reminders to check its work, but the reference is what tells you it's right.

### Step 3. Watch the first minute

No configuration replaces it, says Anthropic's guide. Use it when the run is about to start:

```text
# Prompt
Read docs/briefs/finance-dashboard.md and the designs it lists.
Don't write code yet. Write docs/briefs/finance-dashboard.features.json
with one entry per behavior, every one "passes": false. Then tell me
your plan in ten lines and list every assumption you're making.
Stop there.
```

Read the assumptions line by line. If Claude plans to compute the report in the browser, correct it now. Here it costs one sentence; an hour later, it costs the run.

### Step 4. Set the goal

`/goal` sets a completion condition. After each turn, a separate small model checks it against the conversation, and Claude keeps working until it's met. Setting it starts the run:

```text
/goal docs/briefs/finance-dashboard.md is built: every entry in
docs/briefs/finance-dashboard.features.json is "passes": true, shown
by printing the file; npm run typecheck, lint, test, test:emu and
test:e2e exit 0 with output shown; no file under
packages/shared/src/rules changed; or stop after 150 turns
```

That's one message, wrapped to fit. The [goal docs](https://code.claude.com/docs/en/goal) say the evaluator runs no commands and reads no files; it judges only what Claude has shown. So the condition asks for printed evidence, says what must not change, and ends with a turn clause. `/goal` alone shows status, and `/goal clear` stops it (Appendix E covers resuming).

### Step 5. Back the goal with a `Stop` hook

`/goal` is a model's judgment. A `Stop` hook keeps Claude working until the check passes (Chapter 4), and it's already in the worktree.

### Step 6. Cap it from outside, too

The turn clause is a judgment, too. For a hard stop, run the goal headless instead of typing it. Exit after the first turn, then continue that session from the worktree's folder; `--continue` keeps the first turn and your corrections. The goal file holds the `/goal` message on one line:

```bash
claude -p --continue "$(cat docs/briefs/finance-goal.txt)" \
  --permission-mode auto --max-turns 200 --max-budget-usd <budget> \
  --output-format stream-json --verbose > ~/finance-run.log
```

- **`--max-turns`** ends the run with an error at the limit. Set it well above need. It works in print mode only.
- **`--max-budget-usd`**, also print mode only, stops at an estimated spend that real spend can pass. Back it with an account spend limit.
- **Under `-p`, auto mode** denies a blocked action and carries on, and repeated blocks don't pause the run. Check the [permission modes docs](https://code.claude.com/docs/en/permission-modes) first.
- **Stream JSON to a log,** or a long run looks stuck. A `-p` run started with `-w` leaves its worktree behind (Chapter 12).

**In your repo:** rehearse on a small job: worktree, short first turn, `/goal` with a turn clause, then `-p` with `--max-turns`.

## Keep a long run on track across sessions and units

For work that outgrows one session, or one change repeated many times:

### Leave notes when the run spans sessions

Anthropic's article on [harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) starts with a JSON feature list where every item fails, because the model rewrites JSON less than Markdown. Later sessions flip only `passes`, one feature and one commit at a time. Acme's file from step 3:

```json
{ "features": [
  { "id": "queue-oldest-first", "design": "queue.png", "passes": false },
  { "id": "report-by-category", "design": "report.png", "passes": false },
  { "id": "csv-matches-report", "design": "report.png", "passes": false }
] }
```

Hand off with a progress file (Chapter 3), too. A `SessionStart` hook with the `compact` matcher puts it back into context after every compaction:

```json
{
  "hooks": {
    "SessionStart": [{
      "matcher": "compact",
      "hooks": [{ "type": "command", "command":
        "cat \"$CLAUDE_PROJECT_DIR\"/PROGRESS.md 2>/dev/null || true" }]
    }]
  }
}
```

The notes survive word for word; `|| true` keeps it quiet when there's no file.

### Use /batch when the pie is one change, repeated

For one mechanical change across many files, run `/batch <instruction>`. It splits the work into independent units (Appendix E) and shows you the plan, then runs each unit in its own worktree and opens a PR for it. Land any shared foundation first. Use it only when the units are truly independent.

**In your repo:** before a multi-session run, have Claude write the feature list, and add the re-inject hook.

## What to enforce: budget for the ways a long run goes wrong

Give each failure mode a limit before you start.

| Risk | What it looks like | What limits it |
| --- | --- | --- |
| Spend | Hours of turns and tool calls | Turn clause, `--max-budget-usd`, a spend limit |
| Early wrong guess | An hour built on one bad assumption | A short first turn you read |
| Scope creep | Screens and options nobody asked for | Scope limits; the reviewer flags extras |
| Tests that pass by design | Assertions that mirror the code | Totals against seeded data; mutation check |
| Unattended actions | A push, a deploy, an injected instruction | Worktree, deny rules, sandbox, no push |

The early wrong guess costs most, because it compounds. Set spend caps from your first few runs, since `/usage` shows where it went (Chapter 12).

**In your repo:** for your next long run, write the limit you'll use for each row.

## How you know it worked: grade it with a judge that didn't build it

Anthropic's [harness-design write-up](https://www.anthropic.com/research/harness-design-long-running-apps) found that agents reliably overrate their own output, and that a skeptical outside evaluator is far easier to tune. Grade the run three ways.

**A reviewer that didn't write it.** Review in a fresh context (Chapter 11): `/code-review` for bugs, then the read-only reviewer subagent against the brief. Use it when a run says it's done:

```text
# Prompt
Use the reviewer subagent. Compare the diff between main and
worktree-finance-dashboard with docs/briefs/finance-dashboard.md.
Check every guardrail and scope limit against the changed files, and
check that each validation item has a real test behind it. Report
gaps that affect correctness. Skip style.
```

**The reference.** In another fresh session, have Claude screenshot each screen with the Playwright MCP server and list every difference from its design.

**You.** Check one total by hand. Then break the code on purpose and see if a test fails (Chapter 4): make the report sum `amount` instead of `amountBase`. If nothing goes red, the test is weaker than it looks.

**In your repo:** grade your next long run in two fresh sessions: one against the brief, one against the reference.

## Treat the result as a draft, and land it as slices

What comes back is a draft. Start with its shape. Use it when a long run has finished:

```text
# Prompt
Don't change anything. Map the diff between main and this branch.
Group files by layer: shared, api, web, tests, docs. Give each group
three lines on what it does and why. Flag anything outside the
brief's scope or guardrails. Then list every decision you made that
the brief didn't dictate.
```

Sort that last list three ways:

- **Keep.** Claude built the CSV from the rows the screen renders, so the two can't disagree. Nobody asked, and it's better.
- **Fix.** A formatter called `toFixed` on a float. Fix it in that file's slice.
- **Discard.** A date-range picker the brief ruled out. Delete it without regret.

Then land it the Chapter 6 way, as small bottom-up slices. The run's branch becomes a quarry you pull finished files from:

```bash
git switch -c finance-report main
git checkout worktree-finance-dashboard -- \
  packages/shared/src/reports apps/api/src/routes/finance.ts
```

Run the checks and open the first PR. Acme lands three: the report rule and route, the screen and CSV, then the Finance queue.

If the map shows a bad foundation, such as a Finance check only in the UI, don't patch it. Fix the brief and run again. As Anthropic's migration write-up puts it, you don't fix the code; you fix the process that produced it.

**In your repo:** after your next long run, ask for the diff map before reading any code.

## Checklist for your repo

- [ ] Write down what done looks like: a spec, failing tests, or a `/goal` stated as evidence.
- [ ] Make sure it can check itself: tests, a `Stop` hook, a review step.
- [ ] Limit its reach: a worktree, deny rules, `dontAsk` with `--allowedTools`, the sandbox, one branch.
- [ ] Give it a stop: `--max-turns` or `--max-budget-usd` on `claude -p`, a turn clause in `/goal`, or an account spend limit.
- [ ] Send the result to a PR or a report, and have a person sign off.
- [ ] Watch the first minute, and press `Esc` at the first wrong turn.
- [ ] Watch the first few runs of anything new before you trust it.

## Try it

1. **On your own repo:** pick a job with a reference to check against, such as designs or an old app. Write its brief from Appendix D, have a fresh session list the questions it leaves open, and fix the brief until the list is short.
2. **On Acme Expenses:** start the Finance dashboard run in a worktree with the short first turn, then set the `/goal`.
3. **On Acme Expenses:** grade the result, ask for the diff map, and land the first slice as its own PR.

## Remember

> **Go big only when a reference can say "done," and land what comes back as slices you can review.**
>
> - The brief carries what Claude can't guess: end state, validation, scope, guardrails, a cap, a sign-off.
> - The builder never grades itself; a fresh reviewer, the reference and you do.
> - The run is a draft: keep the good surprises, and rerun rather than patch a bad foundation.
>
> *From The Principles:* Define "good" before you build; Verify it or contain it.

