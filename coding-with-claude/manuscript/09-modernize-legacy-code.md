# Chapter 9. Modernize Legacy Code Without Changing What It Does

*In a migration, the old app's behavior is the spec, including the parts nobody remembers. This playbook maps the old app, builds a judge before any code is translated, converts one slice at a time, and proves parity before anyone switches.*

**You'll set up:** a migration map, a parity suite, a path-scoped migration rules file, a deny rule that keeps `legacy/` read-only, and a capped fan-out loop.

A support outsourcer rewrote the rota tool its call-center agents use to swap shifts. The new one was clean React, well tested, and perfect in the demo. Then the first pay period closed, and overnight pay was wrong for a whole floor of agents.

A stored procedure held a rule nobody had written down: a shift that crossed midnight counted toward the day it started. The new code "fixed" it by splitting shifts at midnight. The tests were fine. They checked the new app against the team's beliefs about the old one, not against the old app itself.

## When to use this playbook

Use it when an existing app's behavior is the spec: a framework or language migration, or a port to a new stack. Claude Code is very good at reading old code and writing new code. Your job is to make sure it can't quietly change what the software does.

Don't use it when the behavior is meant to change. That's a feature, so write a slice spec (Chapter 6).

## The moves at a glance

1. Map the old app, and spend your own hours on the map.
2. Build the judge before you translate a line.
3. Decide the target once, and show Claude one finished screen.
4. Convert in slices, not layers.
5. Prove parity on behavior, screens and data, then cut over.

## Map the old app before you change a line

Acme's legacy tool is an AngularJS app, a PHP back end and a MySQL database. Copy its source into the new repo under `legacy/`, so Claude reads it next to the code it writes.

Start with an inventory, in plan mode (Chapter 2). The three parts can be read independently, so ask for subagents. Subagents buy parallelism and quiet logs for extra tokens (Chapter 3), and a big, separable read is where that pays.

Use it when you inherit code you're about to replace:

```text
# Prompt
Read the legacy app in legacy/. Use subagents to cover each area:
legacy/web (AngularJS), legacy/api (PHP), legacy/db (MySQL schema).
Don't change any code. Plan a migration map with these sections:
1. Screens: AngularJS route, controller, template, endpoints called.
2. Endpoints: PHP file, method, inputs, outputs, auth checks.
3. Data: tables, columns, types, and how each maps to Firestore.
4. Hidden rules: any business logic in a controller, filter, PHP
   script or SQL query. Cite file and line for each one.
5. Slices: group screens with their endpoints and tables, ordered
   from read-only to riskiest.
```

Approve, let Claude write `migration/map.md`, and read it yourself with the legacy code open. Anthropic's write-up on [running large code migrations](https://claude.com/resources/articles/ai-code-migration) says to "front-load the human hours": an hour on the map saves days of debugging. Part of Acme's map after one review:

```markdown
## Slices
| # | Screen (AngularJS)  | Endpoints (PHP)          | Status   |
| - | ------------------- | ------------------------ | -------- |
| 1 | ExpenseListCtrl     | expenses.php             | done     |
| 2 | ExpenseEditCtrl     | expense.php, save.php    | in work  |
| 3 | SubmitCtrl          | submit.php, fx_rates.php | todo     |
## Hidden rules
- H3 approve.php: no check that approver != owner. Only the UI
  hides the button (approvals.html:41). DECISION: block on server.
- H5 save.php:88: saving a rejected expense resets it to draft.
  DECISION: keep. Parity case: rejected-then-edited.
## Intentional differences
- H3 (self-approval blocked). Approved by product.
```

**Hidden rules** lists logic in places nobody looks, such as a PHP `if` that resets a status. **Intentional differences** lists every change you've chosen to make. If a change isn't on that list, it's a bug. (The full map is at tag `ch09`.)

**In your repo:** before you convert anything, give the old code a `legacy/` folder next to the new code, and have Claude map it first.

## Build the judge before you translate a line

Pin today's behavior with characterization tests (Chapter 4). In a migration they become the judge: tests that run against both codebases, written before any code is translated. Without one, "looks right" is Claude's only signal.

Run the legacy app locally on seeded data. Then have Claude turn the map into parity cases: a request, a user and the legacy response.

Use it when a slice is next and its cases don't exist yet:

```text
# Prompt
For slice 2 in migration/map.md, write parity cases in
tests/parity/cases/. One case per behavior: each validation error,
each status change, and each hidden rule listed for this slice.
Call the running legacy app at http://localhost:8081 to record
the "recorded" response for each case. Don't edit legacy/.
```

The runner makes two assertions per case. The legacy app still returns the recording, so the seed data is stable. The new app returns the same answer, once mapped to the legacy shape (`tests/parity/` at tag `ch09`).

At first every "new app" assertion fails. That's the point: the failing list is your progress bar.

**In your repo:** before you touch an old module, record five of its real responses as fixtures and write a test that replays them against the new code.

## Decide the target once, then show Claude one finished screen

Claude converts better when the target is fixed. Decide layout, state handling and error display once, and write them down. A path-scoped rules file loads only when Claude touches matching files (Chapter 3), which suits rules that matter only during the migration. An excerpt of Acme's `.claude/rules/migration.md`:

```markdown
---
paths:
  - "apps/web/src/screens/**"
  - "apps/api/src/routes/**"
  - "migration/**"
---
- legacy/ is the old app. Read it; never edit it.
- Old behavior is the spec. To change behavior, stop and add it to
  "Intentional differences" in migration/map.md first.
- Mark anything you are unsure about with // TODO(port): <reason>.
```

The full file also names the reference screen, the money parser and the date rule. `TODO(port)` comes from Anthropic's write-up: Claude flags what it's unsure of instead of guessing, and you resolve every marker before a slice merges.

Then build the reference screen. Convert the simplest slice in a closely watched session, and review every file. Once it passes its parity cases, later slices copy it.

The write-up also recommends a throwaway trial: convert slice 2 quickly, feed each mistake into the rules file, reset the branch, and start again.

### Enforce: `legacy/` is read-only

The rules file says "never edit legacy/", but a rules file is advice. Back it with a deny rule in the shared `.claude/settings.json`, where a leading `/` means the folder you start Claude in (your project root):

```json
{
  "permissions": {
    "deny": ["Edit(/legacy/**)"]
  }
}
```

A deny rule is a guardrail; the sandbox is the wall (Chapter 5).

**In your repo:** pick the one directory Claude must never edit during your next migration, and deny it in `.claude/settings.json`.

## Convert in slices, not layers

Layer by layer means nothing works end to end until the last step, so the integration bugs arrive all at once. Slice instead: one screen, its endpoints and its data, finished and tested. Run each slice the same way:

1. Start clean with `/clear`, so the last slice doesn't crowd this one.
2. Enter plan mode and ask for a slice plan (prompt below).
3. Check the plan against the map: every endpoint, hidden rule and parity case for the slice must appear.
4. Approve. Claude writes any missing parity cases first, then the code.
5. Claude runs the typecheck, the tests and the parity suite, and shows you the output.
6. Compare the old and new screens (last section).
7. Resolve every `TODO(port)`, update the map's status column, and commit.

Use it when you start a slice:

```text
# Prompt
We're migrating slice 2 (edit draft) from migration/map.md.
Read the legacy code it lists: legacy/web/app/expenses/edit/,
legacy/api/expense.php and legacy/api/save.php.
Plan only. List every behavior the legacy code has for this slice,
including validation messages and status changes. Name the parity
case that covers each one. If you think a behavior is a bug, flag
it, but plan to keep it unless it's under Intentional differences.
Follow apps/web/src/screens/expense-list/ as the pattern.
```

Notice the last two instructions. In a migration, tidying up is how behavior quietly changes, so Claude reports suspected bugs instead of fixing them.

### Run many conversions at once, carefully

Acme's AngularJS app has a dozen small filters, and each becomes a typed function with a test. That's a fan-out loop: `claude -p` runs one prompt and exits, once per file.

```bash
tools="Read,Edit,Bash(npm test *),Bash(git add *),Bash(git commit *)"
for f in $(cat migration/filters.txt); do
  claude --bare -p "Port $f per migration/port-filter.md. Reply OK or FAIL." \
    --allowedTools "$tools" \
    --permission-mode dontAsk \
    --max-turns 20
done
```

Each flag earns its place:

- **`--bare`** skips the repo's hooks, Skills and `CLAUDE.md`, so every run starts the same, and it needs an API key (Chapter 12). `migration/port-filter.md` holds everything a port needs.
- **`--allowedTools` with `dontAsk`** pre-approves what a port needs and refuses the rest.
- **`--max-turns`** stops a run that wanders (Chapter 10).

Anthropic's best-practices guide says to try a loop like this on a few files first, read the results, fix the prompt, then run the rest. Bigger slices can run in parallel if you give each session its own worktree (Chapter 12), but they still merge one at a time.

**In your repo:** find one repetitive change in your backlog, write its instructions to a file, and run the loop on two items.

## Watch for the five ways migrations go wrong

Most migration bugs fall into five families, each with a check that must exist before the code arrives.

| Failure | Acme example | What catches it |
| --- | --- | --- |
| Silent improvement | New form rejects future dates | Parity cases; differences list |
| Lost edge case | Rejected-then-edited stays rejected | One parity case per hidden rule |
| Money drift | FLOAT 19.99 becomes 1998 cents | Parse strings; reconcile sums |
| Date shift | March 1 becomes February 28 | Date strings; near-midnight case |
| Auth difference | Manager approves own expense | Parity case per role and owner |

**Silent improvements** are the hardest to see, because the new code looks better. When a parity case fails, check the differences list first. If the change isn't listed, the new code is wrong.

**Money and dates** fail at the edges. Parse legacy money from its two-decimal string into integer cents, never through a float. Keep calendar dates as `YYYY-MM-DD` strings. Then ask for a case at each edge.

Use it when a slice touches amounts or dates:

```text
# Prompt
List every place slice 3 reads a legacy amount or date, with file
and line. For each one, write a parity case at the edge: 0.01, a
value with a thousands separator, and an expense dated just after
midnight. Record them from the legacy app. Don't change any code.
```

**Auth differences** hide because the two apps check permissions in different places. The map's H3 is one: only the old UI stopped managers approving their own expenses. Write a parity case per role, as owner and non-owner, for every action.

**In your repo:** for the module you're replacing, write one parity case per role for its riskiest action.

## How you know it worked: prove parity, then keep both apps running

Prove parity three ways before anyone switches. **Behavior** is the parity suite: every case passes, and every difference is listed and approved.

**Screens** come next, through the Playwright MCP server from Chapter 3. Use it when a slice passes its parity cases:

```text
# Prompt
Use the Playwright MCP server. Log in to the legacy app at
http://localhost:8081 and the new app at http://127.0.0.1:5000
as the same manager. Open the approvals queue in both. Take a
screenshot of each and list every difference in data, sort order,
labels, and empty or error states. Don't fix anything yet.
```

A new layout is expected; a different sort order is a bug. Fix it, and pin it with an end-to-end test.

**Data** is the proof finance asks about. Have Claude write `migration/reconcile.ts`, comparing counts and money totals per status and currency:

```text
status    currency  legacy_n  new_n  legacy_cents  new_cents  ok
approved  USD           4112   4112      38104220   38104220  yes
approved  EUR            603    603       4880315    4880315  yes
rejected  USD            211    210        190450     189950  NO
```

Every row must say yes. A NO is never "close enough." Here Claude finds the missing expense by legacy ID: a NULL currency the script skipped silently. Make the script fail loudly, fix the mapping, and migrate again.

Then cut over in steps, with both apps running:

1. **Rehearse.** Migrate a production copy nightly and reconcile, until several runs are clean.
2. **Pilot.** Move one team; everyone else stays on the old app.
3. **Freeze.** Make the old app read-only, migrate, and reconcile.
4. **Switch.** Move everyone. Keep the old app read-only for disputes.
5. **Retire.** Archive `legacy/` after a reporting cycle nobody needed it.

The old app is the reference until the end. Only it can settle "but it used to do this."

**In your repo:** before your next cutover, have Claude write a reconcile for one table, and agree that any NO blocks the switch.

## Checklist for your repo

- [ ] Explore unfamiliar code in plan mode before you ask for changes.
- [ ] In a migration, list every intended behavior change before you make it.
- [ ] Write and lock the tests first when the tests are the spec.
- [ ] Block edits to files that must never change with a deny rule or a `PreToolUse` hook.
- [ ] Try a fan-out on two or three items before the full list.

## Try it

1. **On your own repo:** pick the oldest module you own. In plan mode, ask Claude for a map of its hidden rules, with file and line for each. Check three of them against the code.
2. **On Acme Expenses:** in plan mode, have Claude map the legacy approve flow (`queue.php`, `approve.php`, the approvals screen). Check each hidden rule against the PHP, and find the self-approval gap.
3. **On Acme Expenses:** record five parity cases for slice 2: a valid save, a missing amount, a negative amount, and editing a submitted and a rejected expense. All five "new app" assertions should fail.

## Remember

> **In a migration, the old app's behavior is the spec, so build the judge before you translate a line.**
>
> - Map the hidden rules, then pin each one with a parity case.
> - Convert in slices; every behavior change goes on the list first.
> - Reconcile counts and money to the cent before you switch.
>
> *From The Principles:* Define "good" before you build; Change one thing and measure it.

