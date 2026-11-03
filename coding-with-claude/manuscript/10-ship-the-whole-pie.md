# Chapter 10. Ship the Whole Pie

*Chapter 8 shipped one small slice at a time. This chapter covers the other end: handing Claude Code a whole application or a whole migration in one run that may last an hour or more. You get a brief that front-loads everything Claude can't guess, a run that can't wander or quit early, a grader that isn't the builder, and a way to turn the result into pull requests you can actually review.*

A solo consultant had a Friday and a folder of screenshots. Her client, a small chain of physiotherapy clinics, wanted a booking tool: a calendar, a patient list, a waiting list and reminders. On a normal week she'd have written six slice specs and started on the first. This time she wrote one page instead. It said what done looked like (the screenshots), how to check it (a Playwright spec per screen, typecheck, the test suite), what was out (payments, text messages), and what Claude must not touch. She started the run on a fresh branch, watched the first minute, and went to lunch.

When she came back, the app ran. It wasn't built the way she would have built it. The waiting list used an approach she'd never have picked, and it was better than her plan. It had also grown a settings page nobody asked for. She kept the first, deleted the second, and spent the afternoon turning one huge branch into four pull requests a client's reviewer could read.

## Go big only when the work has an oracle

A long run works for the same reason a short one does. Anthropic's best-practices guide for Claude Code puts it simply: give Claude a check that comes back pass or fail, and it can keep going without you watching. For a whole application, the check has to cover the whole application. You need an oracle: something outside Claude that can say "this is right" for every part of the work.

Two kinds of work come with one built in.

- **A migration.** The old app is both the spec and the test. Chapter 4 called it the oracle and kept it running until the end. Every parity case asks the same question: does the new app do what the old one did?
- **A new app from designs.** Screenshots or mockups define "done" screen by screen. Anthropic's guide lists a browser screenshot next to the mockup as one of the checks Claude can read.

Anthropic's write-up on building a C compiler with parallel Claudes makes the point from the other side. The team used a known-good compiler as an oracle, and the lesson they drew was blunt: the verifier has to be close to perfect, or Claude solves the wrong problem. Anthropic's [code migration write-up](https://claude.com/blog/ai-code-migration), whose process starts by building a judge, reports a Python codebase ported to 165,000 lines of TypeScript over a weekend. Even that port ran end to end three times, and only the third output was kept.

With an oracle and a good brief, one long run can carry a full migration, or turn a folder of designs into a new app. The result won't be built exactly the way you'd have built it. Sometimes that's the cost. Sometimes it's the bonus, because a long run tries approaches you wouldn't have considered, and a few of them are better than yours.

Don't go big when any of these is true:

- **There's no way to check.** If "done" means "it feels right," the run ends when the work merely looks finished.
- **The goal is unclear.** Interview first (Chapter 2) and come back with a spec, or keep the work small.
- **The code is production-critical.** Auth middleware, `firestore.rules`, money movement and Chapter 9's approval rule deserve review slice by slice. A run can draft them. It shouldn't land them in one piece.
- **Other teams depend on it.** `packages/shared` and the partner contract in `openapi.yaml` have callers who weren't in the room. A run that reshapes them breaks people you didn't ask.

A useful test: go big only when you could throw the whole result away and lose nothing but tokens and an afternoon.

## Front-load the brief: end state, validation, scope, guardrails

In a short session, a missing fact costs one correction. In a long run, nobody is there to correct it. Anthropic's guide warns about exactly this: a run you start before bed can spend the whole night building on one wrong assumption. So everything Claude can't find by reading the repo goes into the first prompt, as a file.

This book calls that file the brief. It has four parts that only you can supply:

1. **End state.** What done looks like, concretely. "Matches the screenshots in `docs/designs/finance/`" or "behaves like the legacy app on every parity case." Not "a nice dashboard."
2. **Validation.** Exactly how success is checked: which commands, which tests, which screenshot comparisons, which totals must match.
3. **Scope limits.** What is out. A long run with spare time will happily build the feature you were planning for next quarter.
4. **Guardrails.** The technical boundaries: files it must not edit, dependencies it must not add, invariants that must hold, such as integer cents.

The brief also carries two more parts, because a run with nobody watching needs them:

5. **A cap.** A turn or spend limit that ends the run even if the goal is never met.
6. **A sign-off.** Where the result goes and who approves it. For Acme, that's a report file, a branch and a human.

These six parts line up with the five questions in the "Let Claude run without you" section of Anthropic's [best-practices guide](https://code.claude.com/docs/en/best-practices). Before a task runs unattended, the guide asks you to answer each one.

| The guide asks | The brief answers with |
| --- | --- |
| Does it know what done looks like? | End state |
| Can it check its own work? | Validation |
| What's it allowed to touch? | Scope limits and guardrails |
| What stops it? | The cap |
| Where does the result go, and who signs off? | The sign-off |

Here is the brief for this chapter's Acme run, a Finance dashboard built from three design screenshots:

```markdown
# Brief: Finance dashboard

## End state
A /finance area for Finance users that matches docs/designs/finance/:
- queue.png: expenses in awaiting_finance, oldest first. Approve or
  reject through the existing approval route (Chapter 9).
- report.png and report-empty.png: spend by category for one month,
  approved and exported expenses only, in USD from amountBase.
- CSV export of the report month, one row per expense.

## Validation
- npm run typecheck, lint, test, test:emu and test:e2e exit 0.
- One Playwright spec per design. Screenshot each screen and list
  every difference from its design in the report file.
- Report totals equal the seeded expenses to the cent, per category.
  CSV totals equal report totals.

## Scope limits
Out: charts beyond the designs, date ranges, scheduled or emailed
reports, PDF, editing expenses, any change to manager approval.

## Guardrails
- Money is integer cents. Sum amountBase, never amount.
- Don't edit packages/shared/src/rules or any existing test.
- No new npm dependencies. New routes live under /api/v1/finance,
  use requireAuth, check the finance claim, and update openapi.yaml.
- firestore.rules: no changes. Finance reads go through the API.

## Cap and sign-off
Stop after 150 turns. Never push, deploy or touch main. Finish with
docs/briefs/finance-dashboard.report.md: what you built, what you
assumed, what differs from the designs. A human reviews the branch.
```

Every line answers a question Claude would otherwise answer with a guess. "Sum `amountBase`, never `amount`" alone heads off a bug Chapter 9 had to hunt down. Anthropic's [harness-design write-up](https://www.anthropic.com/research/harness-design-long-running-apps) describes the same move between agents: a "sprint contract" that agrees what done means before any code exists. The brief is your sprint contract.

### Plan mode is a gate; the brief is the contract

Plan mode hasn't gone anywhere. The [common workflows page](https://code.claude.com/docs/en/common-workflows) still describes it under "Plan before editing": Claude reads files and proposes a plan, and makes no edits until you approve. For a big multi-file change, it's a useful read-only design gate. Run it once on the brief and the designs, and see how Claude would split the work. Fold anything good back into the brief.

For an hour-long run, though, the brief does the heavier lifting. A plan lives in the conversation. A brief is a file. It survives compaction and a fresh session, and the reviewer reads the same file the builder did. If you can't write the brief yet, use the guide's interview move from Chapter 2: have Claude interview you, write `SPEC.md`, and start the build in a fresh session.

## Set up the run so it can't wander and won't stop early

A long run needs a sealed room, a way to keep going, and a way to stop. Set them up in this order.

**1. Give it its own worktree.** A worktree is a separate checkout on its own branch, so the run can't touch your main checkout.

```bash
claude -w finance-dashboard -n finance-dashboard --permission-mode auto
```

The worktree lands under `.claude/worktrees/finance-dashboard/` on a branch named `worktree-finance-dashboard`. As in Chapter 4, run `npm install` there, list `apps/api/.secret.local` in `.worktreeinclude`, and run emulator suites in one worktree at a time.

**2. Pick permissions for unattended work.** In Manual mode, the run stalls at the first command that needs your approval. Auto mode skips routine prompts, while a classifier checks each action and blocks the ones a person would stop, such as production deploys and force pushes. Your deny rules and `PreToolUse` hooks still apply. Auto mode isn't a security boundary; the sandbox is (Chapter 11).

**3. Watch the first minute.** Anthropic's guide says no configuration replaces it. Make the first turn short on purpose, so you can read it before the long part starts:

```text
# Prompt
Read docs/briefs/finance-dashboard.md and the designs it lists.
Don't write code yet. Write docs/briefs/finance-dashboard.features.json
with one entry per behavior, every one "passes": false. Then tell me
your plan in ten lines and list every assumption you're making.
Stop there.
```

Read the assumptions line by line. If Claude plans to compute the report in the browser, or thinks Finance can read Firestore directly, correct it now. A wrong assumption fixed here costs one sentence. Found an hour later, it costs the run.

**4. Set the goal.** `/goal` sets a completion condition. After each turn, a separate small, fast model checks the condition against the conversation. If it isn't met, Claude starts another turn instead of handing control back. The goal clears when the condition is met or judged impossible. Setting it starts a turn right away, so this is the moment the run begins:

```text
/goal docs/briefs/finance-dashboard.md is built: every entry in
docs/briefs/finance-dashboard.features.json is "passes": true, shown
by printing the file; npm run typecheck, lint, test, test:emu and
test:e2e exit 0 with output shown; no file under
packages/shared/src/rules changed; or stop after 150 turns
```

That's one message, wrapped to fit the page. The [goal docs](https://code.claude.com/docs/en/goal) say the evaluator doesn't run commands or read files; it judges only what Claude has shown in the conversation. So the condition asks Claude to print the evidence, names the checks, states what must not change, and ends with a turn clause. Run `/goal` with no argument to see the turns evaluated and the token spend so far. `/goal clear` stops it.

**5. Back the goal with a Stop hook.** `/goal` is still a model making a judgment. Anthropic's guide puts it on the "Claude decides" side of its table, and puts tests, typecheck and a `Stop` hook on the "Claude Code enforces" side. Chapter 7's `tests-green.sh` hook is committed in `.claude/settings.json`, so it's already in the worktree. It refuses to let a turn end while the unit tests are red. For a long run, Chapter 7's advice applies: drop the `stop_hook_active` check if you want the hook to keep sending Claude back.

**6. Cap it from outside, too.** The turn clause lives inside the goal, so it's also a model's judgment. For a hard stop, do the short first turn interactively, then run the same goal headless with `-p` in the same worktree, where the CLI enforces the limits:

```bash
claude -w finance-dashboard -p "$(cat docs/briefs/finance-goal.txt)" \
  --permission-mode auto --max-turns 200 --max-budget-usd 40 \
  --output-format stream-json --verbose > finance-run.log
```

The goal file holds the `/goal` message above, saved as a single line, so the shell passes it as one inline prompt, the way the goal docs show `-p` used. `--max-turns` ends the run with an error at the limit. Treat it as a backstop, set well above what you expect the run to need, and let the goal decide when the work is done. `--max-budget-usd` stops the run once estimated spend reaches the amount. Both work in print mode only. The budget is a client-side estimate that spend can pass, so leave headroom, and pick a number you'd be fine losing. A spend limit on your account backs up both. Two more headless details: a `-p` worktree isn't cleaned up for you, and a long goal with text output looks stuck, so stream JSON to a log.

### Leave notes when the run spans sessions

Some pies take more than one session. Anthropic's article on effective harnesses for long-running agents describes what works. Start with a feature list where every item is marked failing, and let later sessions flip only the `passes` field. JSON was chosen because the model is less likely to rewrite it than Markdown. Each new session reads the git log and a progress file and runs a basic end-to-end check first. Then it builds one feature, commits, and updates the notes.

Acme's `features.json` from step 3 is exactly that list:

```json
{
  "features": [
    { "id": "queue-oldest-first", "design": "queue.png", "passes": false },
    { "id": "queue-approve", "design": "queue.png", "passes": false },
    { "id": "report-by-category", "design": "report.png", "passes": false },
    { "id": "report-empty", "design": "report-empty.png", "passes": false },
    { "id": "csv-matches-report", "design": "report.png", "passes": false }
  ]
}
```

Ask Claude to append to the report file after every commit: what passed, what's next, what it assumed. When you resume, with the command Claude Code prints as you exit and keep the worktree, it restores an active goal, with a fresh turn count and timer.

### Use /batch when the pie is one change, repeated

Some whole-codebase work isn't an app. It's one mechanical change across many files, such as moving every screen of an older React app from `useEffect` fetching to TanStack Query hooks. For that, the commands page lists `/batch`:

```text
/batch move useEffect data fetching in src/screens to TanStack Query hooks
```

Before you run it, land the shared part in a commit of its own: the `QueryClient`, its provider and the key factories. Then every unit builds on the same foundation instead of inventing its own. `/batch` researches the codebase, splits the work into 5 to 30 independent units, and shows you the plan. Once you approve, one background subagent per unit works in its own worktree, implements its unit, runs the tests, and publishes its change as a PR. That's a whole pie that arrives already sliced. Use it only when the units really are independent. A new app, where the report screen depends on the report route, needs one run that sees everything.

## Grade it with a judge that didn't build it

Anthropic's harness-design write-up is frank about self-grading. Its harness splits the work between a planner, a generator and an evaluator, because agents reliably overrate their own output. The authors found it far easier to tune a separate, skeptical evaluator than to make the builder critical of itself. In one comparison, a solo run took about twenty minutes and $9, and its core feature didn't work. The full harness ran for six hours and cost about $200. Grading isn't free, and skipping it isn't either.

Grade the Acme run three ways.

**A reviewer that didn't write it.** Open a fresh session on the branch and run `/code-review main...worktree-finance-dashboard`. Then have the read-only reviewer subagent from Chapter 11 compare the branch with the brief:

```text
# Prompt
Use the reviewer subagent. Compare the diff between main and
worktree-finance-dashboard with docs/briefs/finance-dashboard.md.
Check every guardrail and scope limit against the changed files, and
check that each validation item has a real test behind it. Report
gaps that affect correctness. Skip style.
```

**The oracle.** In another fresh session, have Claude use the Playwright MCP server to screenshot each Finance screen and list every difference from its design. A context that didn't build the screen catches what the builder explained away. In a migration, the oracle is the parity suite against the old app. The C compiler write-up adds a caveat worth taping to your monitor: it's easy to see tests pass and assume the job is done, and that's rarely true.

**You.** Run `npm run dev`, sign in as a Finance user, approve something, and export a CSV. Open it in a spreadsheet and check one category total by hand. Then check the tests themselves, because the agent wrote them to pass. Use Chapter 7's mutation check: change the report to sum `amount` instead of `amountBase` and confirm a test fails. If nothing goes red, the totals test asserts less than it claims.

## Treat the result as a draft, and land it as slices

What comes back is a draft. A good one can save you days. It still isn't a pull request.

Start with the map, not the code. A thousand-line diff read top to bottom teaches you nothing. Ask for the shape first:

```text
# Prompt
Don't change anything. Map the diff between main and this branch.
Group files by layer: shared, api, web, tests, docs. Give each group
three lines on what it does and why. Flag anything outside the
brief's scope or guardrails. Then list every decision you made that
the brief didn't dictate.
```

That last list is where the surprises are. Sort them into three piles.

- **Keep.** In the Acme run, Claude built the CSV from the same report rows the screen renders, so the file and the screen can't disagree. Nobody asked for that, and it's better than a separate export query. Keep ideas like this, even when they're not what you planned.
- **Fix.** A guardrail slipped: a formatter called `toFixed` on a float. The reviewer caught it. It goes on the list for the slice that carries that file.
- **Discard.** A date-range picker that isn't in any design. The brief said no date ranges. Delete it, and don't feel bad about it.

Then land the work the Chapter 8 way: as slices, bottom-up, each with its own spec and a small PR. The run's branch becomes a quarry you pull finished files from:

```bash
git switch -c finance-report main
git checkout worktree-finance-dashboard -- \
  packages/shared/src/reports apps/api/src/routes/finance.ts
npm run typecheck && npm test && npm run test:emu
```

For Acme that's three slices: the report rule and its API route with `openapi.yaml`; then the report screen and the CSV; then the Finance queue. Each one gets its layer specialist as reviewer and runs through Appendix D. Three readable PRs beat one giant PR that nobody really reviews.

Sometimes the map shows a bad foundation. The report sums the wrong field everywhere, or the Finance check lives only in the UI. Don't patch an hour of code built on a wrong idea. Fix the brief and run again. A rerun from a sharper brief is often cheaper than the patching. Anthropic's migration write-up states the principle as its thesis: you don't fix the code, you fix the process that produced it. The brief, the goal, the hook and the judge are that process.

## Budget for the ways a long run goes wrong

A long run multiplies everything, including mistakes. Know the failure modes before you start, and give each one a limit.

| Risk | What it looks like | What limits it |
| --- | --- | --- |
| Spend | Hours of turns and tool calls | Turn clause, `--max-budget-usd`, a spend limit |
| Early wrong guess | An hour built on one bad assumption | A short first turn you read |
| Scope creep | Screens and options nobody asked for | Scope limits; the reviewer flags extras |
| Tests that pass by design | Assertions that mirror the code | Totals against seeded data; mutation check |
| Unattended actions | A push, a deploy, an injected instruction | Worktree, deny rules, sandbox, no push |

Spend is the obvious one. Every turn re-sends the conversation, subagents count against the same usage, and the goal's check adds a little more. Check `/usage` after your first few runs, so your caps come from evidence.

The early wrong guess is the expensive one, because it compounds. A wrong idea in turn three is load-bearing by turn forty. That's why this chapter's first turn stops and shows you its assumptions.

Security matters more when nobody's watching. An unattended run reads repo content, docs pages and maybe issues, and any of them can carry injected instructions. Keep secrets out of reach, never give the run a way to push to `main` or deploy, and let branch protection have the last word. Chapter 11 covers these defenses in depth.

## Dos and don'ts

| Do | Don't |
| --- | --- |
| Go big when an oracle, such as designs or the old app, can say "done." | Start a long run on a goal you can only judge by feel. |
| Put end state, validation, scope, guardrails, a cap and a sign-off in a brief file. | Explain the job in a long chat and hope it survives compaction. |
| Make the first turn stop with a plan and its assumptions, and read them. | Walk away before you've seen what Claude thinks the job is. |
| Write the `/goal` condition as evidence Claude must show in the conversation. | Assume the goal's evaluator runs your tests or reads your files. |
| Grade with a fresh reviewer, the oracle and your own eyes. | Accept the builder's own summary as the verdict. |
| Read the diff map first, then keep, fix or discard each decision. | Review a giant diff top to bottom, or merge it as one PR. |
| Rerun from a sharper brief when the foundation is wrong. | Patch an hour of code built on a bad assumption. |

## Try it on Acme Expenses

1. Write the Finance dashboard brief from Appendix E. Save three design images in `docs/designs/finance/`; rough mockups are fine. Open a fresh session and ask Claude to list every question the brief leaves open. Fix the brief until the list is short.
2. Start the run in a worktree in auto mode. Send the short first-turn prompt from this chapter, read the assumptions, then set the `/goal`. Check its status with `/goal` every so often and note the turns and token spend.
3. Grade the result: `/code-review` and the reviewer subagent in fresh sessions, then a screenshot comparison against the designs. Change the report to sum `amount` and confirm a test fails.
4. Ask for the diff map, sort the decisions into keep, fix and discard, and land the first slice as its own PR. For a bigger pie, try the migration variant: with Chapter 4's parity suite and map in place, set a goal that every parity case passes and every slice in `migration/map.md` says done.

## Remember

> **Go big only when an oracle can say "done," and land what comes back as slices you can review.**
>
> - The brief carries what Claude can't guess: end state, validation, scope, guardrails, a cap, a sign-off.
> - The builder never grades itself; a fresh reviewer, the oracle and you do.
> - The run is a draft: keep the good surprises, and rerun rather than patch a bad foundation.
>
> *From The Principles:* Define "good" before you build; Verify it or contain it.
