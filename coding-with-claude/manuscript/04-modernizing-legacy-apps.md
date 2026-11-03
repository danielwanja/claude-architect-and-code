# Chapter 4. Modernize a Legacy App Without Losing Its Behavior

*This chapter gives you a migration playbook you can run with Claude Code: map the old app, pin its behavior with tests, convert it one slice at a time, and prove parity before you switch. You will move Acme's AngularJS, PHP and MySQL expense tool to the new stack without losing the rules nobody wrote down.*

A hospital IT team rewrote its shift-swap tool. The old app was a tangle of jQuery and stored procedures. The new one was clean React and well tested, and it looked perfect in the demo. Then the first payroll period closed, and night-shift pay was wrong for forty nurses.

The old code had a rule buried in a stored procedure. A shift that crossed midnight counted toward the day it started, not the day it ended. Nobody had written that down. The new code "fixed" it by splitting shifts at midnight, which seemed obviously right. It took two weeks of payroll complaints to find the line.

The team's tests were fine. They just tested the new app against the team's beliefs about the old one. Nobody had tested the new app against the old app itself.

That is the core lesson of this chapter. In a migration, the old behavior is the spec, including the parts nobody remembers. Claude Code is very good at reading old code and writing new code. Your job is to make sure it can't quietly change what the software does along the way.

## Map the old app before you change a line

Acme's legacy expense tool has three parts. An AngularJS 1.x single-page app has controllers, templates and a few custom filters. A PHP back end has one script per endpoint. A MySQL database holds expenses, users and the manager hierarchy. You copy the old source into the new repo under `legacy/`, so Claude can read it next to the code it writes.

Start with an inventory, not a conversion. Ask Claude to read the whole legacy app and write a migration map to `migration/map.md`. The map becomes the plan, the checklist and the record of decisions for the entire project.

Start the session in plan mode, so Claude reads and reasons but doesn't edit source files. Press `Shift+Tab` until the status bar shows plan mode, or launch with `claude --permission-mode plan`. The three parts of a legacy app can be read independently, so ask Claude to use subagents. They read the areas in parallel, each in its own fresh context, and return summaries instead of pages of PHP. Each one costs extra tokens, so this pays off for big, separable reads like this one, not for every question.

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

When the plan looks right, approve it and let Claude write the file. Then read the map yourself, with the legacy code open. This is where your hours count. [Anthropic's write-up on its own large-scale code migrations](https://claude.com/blog/ai-code-migration) puts it bluntly: "Front-load the human hours." An hour spent correcting the map saves days of debugging converted code.

Here is part of Acme's map after one review pass:

```markdown
# Acme legacy migration map

## Slices
| # | Screen (AngularJS)  | Endpoints (PHP)          | Status   |
| - | ------------------- | ------------------------ | -------- |
| 1 | ExpenseListCtrl     | expenses.php             | done     |
| 2 | ExpenseEditCtrl     | expense.php, save.php    | in work  |
| 3 | SubmitCtrl          | submit.php, fx_rates.php | todo     |
| 4 | ApprovalQueueCtrl   | queue.php, approve.php   | todo     |
| 5 | ExportCtrl          | export.php               | todo     |

## Hidden rules
- H3 approve.php: no check that approver != owner. Only the UI
  hides the button (approvals.html:41). DECISION: block on server.
- H5 save.php:88: saving a rejected expense resets it to draft.
  DECISION: keep. Parity case: rejected-then-edited.
- H8 expenses.amount is FLOAT. expense.php formats it with
  number_format($amount, 2), e.g. "1,234.50". DECISION: parse
  that string; never use the float.
- H9 expense_date is DATETIME in server local time.

## Intentional differences
- H3 (self-approval blocked). Approved by product.
- FX: legacy converts at approval from a monthly table. New app
  converts at submission from the rates provider (Chapter 5).
```

Two sections in that map matter most. "Hidden rules" lists logic Claude found in places nobody looks: an AngularJS filter that rounds, a PHP `if` that resets a status, a SQL `WHERE` that skips zero-amount rows. "Intentional differences" lists every behavior you have decided to change on purpose. If a change isn't on that list, it is a bug.

## Pin today's behavior with characterization tests

A characterization test records what the system does now, not what it should do. You don't judge the output. You capture it, and then you fail any build that changes it. Chapter 7 covers this kind of test in more depth. Here you need just enough to act as a judge between the old app and the new one.

That idea also comes from Anthropic's migration write-up: build the judge first. That means tests that run against both codebases, before any code is translated. Without a judge, "the new screen looks right" is the only signal Claude has, and you end up doing all the checking by hand.

Get the legacy app running locally the way your team already does, with a seeded copy of the database. Then ask Claude to turn the map into parity cases. Each case is a JSON file with a request, a user and the response the legacy app returned.

```text
# Prompt
For slice 2 in migration/map.md, write parity cases in
tests/parity/cases/. One case per behavior: each validation error,
each status change, and each hidden rule listed for this slice.
Call the running legacy app at http://localhost:8081 to record
the "recorded" response for each case. Don't edit legacy/.
```

The test runner is small. It checks two things for every case. First, the legacy app still returns the recording, which proves your seed data is stable. Second, the new app returns the same answer after you translate the legacy shape into the new one.

```ts
// tests/parity/expenses.parity.test.ts
import { readdirSync, readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { callLegacy, callNew } from "./clients";
import { fromLegacy } from "./normalize";

const dir = "tests/parity/cases";
const cases = readdirSync(dir).map((file) =>
  JSON.parse(readFileSync(`${dir}/${file}`, "utf8")),
);

test.each(cases)("$name: legacy still matches recording", async (c) => {
  expect(await callLegacy(c.request)).toEqual(c.recorded);
});

test.each(cases)("$name: new app matches legacy", async (c) => {
  expect(await callNew(c.request)).toEqual(fromLegacy(c.recorded));
});
```

The normalizer is where you encode the agreed mapping between old and new shapes. Keep it boring and explicit, because every line in it is a claim about equivalence.

```ts
// tests/parity/normalize.ts (excerpt)
import { legacyAmountToCents } from "../../migration/legacy-money";
import type { ExpenseView, LegacyExpense } from "./types";

const STATUS = [
  "draft", "submitted", "approved", "rejected", "exported",
] as const;

export function fromLegacy(row: LegacyExpense): ExpenseView {
  return {
    id: `legacy-${row.id}`,
    amount: legacyAmountToCents(row.amount), // "129.99" -> 12999
    currency: row.currency,
    status: STATUS[Number(row.status)],
    date: row.expense_date.slice(0, 10), // keep the calendar date
  };
}
```

Run the suite inside the emulators, with the legacy app up: `firebase emulators:exec "npx vitest run tests/parity"`. At the start of the project, every "new app" test fails. That is the point. The failing list is your progress bar.

Don't stop at the API. A few cases should cover what the old screens show: an empty list, a long note that wraps, a rejected expense with its reason. You'll compare those visually later in this chapter.

## Decide the target once, then show Claude one finished screen

Claude makes better conversions when the target is fixed and visible. Don't let each slice reinvent folder layout, state handling or error display. Decide those once and write them down.

Acme's project CLAUDE.md already holds the stack, the commands and the money rule (Chapter 3 built it). Migration rules only matter while Claude touches converted code, so put them in a path-scoped rules file. It loads only when Claude works on matching files.

```markdown
---
paths:
  - "apps/web/src/screens/**"
  - "apps/api/src/routes/**"
  - "migration/**"
---

# Legacy migration rules

- legacy/ is the old app. Read it; never edit it.
- Old behavior is the spec. To change behavior, stop and add it to
  "Intentional differences" in migration/map.md first.
- Copy the patterns in apps/web/src/screens/expense-list/.
- Parse legacy amounts with migration/legacy-money.ts.
  Never multiply a float by 100.
- Legacy dates are calendar dates. Keep the YYYY-MM-DD string;
  never pass them through new Date().
- Mark anything you are unsure about with // TODO(port): <reason>.
```

The `TODO(port)` marker is another idea from Anthropic's migration write-up. Claude flags code it isn't sure about instead of guessing. Before a slice merges, you search for the marker and resolve each one.

The rules file says "never edit legacy/", but CLAUDE.md and rules files are advice, not enforcement. Back the important ones with a deny rule in the shared `.claude/settings.json`. A leading `/` in a project settings file means the project root.

```json
{
  "permissions": {
    "deny": ["Edit(/legacy/**)"]
  }
}
```

A deny rule stops Claude's edit tools, not a shell command, so it's a guardrail, not a security boundary. Chapter 11 covers the sandbox, which is.

Next, build the reference screen. Pick the simplest slice, the read-only expense list, and convert it with Claude in a normal, closely watched session. Review every file. Argue about naming. Get the loading, empty and error states right. When it passes its parity cases, it becomes the pattern that every later slice copies.

Anthropic's migration write-up also recommends a throwaway trial: run a mini-migration and discard it. Try converting slice 2 quickly, look at where Claude went wrong, and feed each lesson back into the rules file. Then reset the branch and start slice 2 properly. The rules file gets better, and the real conversion starts with fewer surprises.

## Convert in slices, not layers

The tempting plan is layer by layer: migrate the database, then port every PHP endpoint, then rewrite every screen. It fails for a simple reason. Nothing works end to end until the very last step, so you find the integration bugs all at once, at the end.

Slice instead. A slice is one screen plus its endpoints plus the data they touch. Acme's map orders them from read-only to riskiest: list, edit a draft, submit, approve, export. Each finished slice is a working, tested piece of the new app.

This is how big migrations ship. LG CNS reports converting "2,888 of 2,913 APIs" from a 20-year-old system in 7 months, and moving 1,340 screens to React ([LG CNS customer story](https://claude.com/customers/lg-cns)). Your expense tool is smaller. The method is the same: many small, verified pieces.

Run each slice the same way:

1. Start a fresh session with `/clear`, so the last slice's details don't crowd this one.
2. Enter plan mode and ask for a slice plan (prompt below).
3. Check the plan against the map. Every endpoint, hidden rule and parity case for the slice must appear.
4. Approve the plan. Claude writes any missing parity cases first, then the code.
5. Claude runs `npm run typecheck`, `npm test`, `npm run test:emu` and the parity suite, and shows you the output.
6. Compare the old and new screens visually (next section).
7. Search for `TODO(port)`, resolve each one, update the map's status column, and commit.

The planning prompt does most of the work:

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

Notice the last two instructions. Claude is trained to write good code, and good code tidies things up. In a migration, tidying is how behavior quietly changes. You want Claude to report suspected bugs, not fix them.

### Run many conversions at once, carefully

Some work is repetitive. Acme's AngularJS app has a dozen small custom filters that format dates, amounts and statuses. Each one becomes a typed function with a test. That is a good fit for headless mode: `claude -p` runs one prompt non-interactively. Anthropic's best-practices guide shows a fan-out loop for exactly this kind of job.

```bash
tools="Read,Edit,Bash(npm test *),Bash(git add *),Bash(git commit *)"
for f in $(cat migration/filters.txt); do
  claude -p "Port the AngularJS filter in $f to a typed function in
  apps/web/src/lib/format/. Follow .claude/rules/migration.md.
  Add a Vitest test that pins the legacy outputs listed for it in
  migration/map.md. Run npm test. Return OK or FAIL." \
    --allowedTools "$tools" \
    --permission-mode dontAsk
done
```

`dontAsk` denies anything not pre-approved, so the loop can't wander off. Follow the guide's advice: run it on the first two or three files, read the results, fix the prompt, and only then run the full list. The [headless mode docs](https://code.claude.com/docs/en/headless) cover output formats and the other flags.

Bigger slices can run in parallel, each in its own git worktree. A worktree is a separate checkout on its own branch, so two sessions never edit the same files.

```bash
claude --worktree slice-approvals    # terminal 1
claude --worktree slice-export       # terminal 2
```

Each worktree is a fresh checkout, so run `npm install` in it. Add `.claude/worktrees/` to `.gitignore`. List git-ignored files the tests need, such as `apps/api/.secret.local`, in a `.worktreeinclude` file so they get copied in. The emulators use fixed default ports, so run emulator test suites in one worktree at a time. The [worktrees guide](https://code.claude.com/docs/en/worktrees) has the details.

Parallel slices still merge one at a time, each with a green parity suite. Parallel work helps only when you can review its output at the same pace.

## Watch for the five ways migrations go wrong

Most migration bugs fall into a few families. Each one has a check that catches it early, if you set the check up before the code arrives.

| Failure | Acme example | What catches it |
| -------- | ---------------- | --------------- |
| Silent improvement | New form rejects future dates | Parity cases; differences list |
| Lost edge case | Rejected-then-edited stays rejected | One parity case per hidden rule |
| Money drift | FLOAT 19.99 becomes 1998 cents | Parse strings; reconcile sums |
| Date shift | March 1 becomes February 28 | Date strings; near-midnight case |
| Auth difference | Manager approves own expense | Parity case per role and owner |

**Silent improvements** are the most common and the hardest to see in review. The new code looks better than the old code, and that's the problem. When a parity case fails, ask Claude which side is "right" only after you check the differences list. If the change isn't listed, the new code is wrong.

**Money** deserves extra paranoia. Acme's legacy `amount` column is a MySQL FLOAT, which stores approximate values. Even in JavaScript, `19.99 * 100` is 1998.9999999999998, so truncating it gives 1998 cents. The fix is to never do float math on legacy money. Have the source format the value as a two-decimal string, then parse the string into integer cents:

```ts
// migration/legacy-money.ts
// number_format() adds thousands separators: "1,234.50"
const AMOUNT = /^(-?)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d{1,2}))?$/;

export function legacyAmountToCents(raw: string): number {
  const m = AMOUNT.exec(raw.trim());
  if (!m) throw new Error(`Unparseable legacy amount: "${raw}"`);
  const [, sign, whole, frac = ""] = m;
  const cents = Number(whole.replaceAll(",", "")) * 100
    + Number(frac.padEnd(2, "0"));
  return sign ? -cents : cents;
}
```

Only integer math touches the digits, so nothing rounds. It throws on anything unexpected, such as a misplaced comma. A loud failure on row 31,207 is far better than a silent rounding error in every report.

**Dates** fail at the edges. Legacy `expense_date` is a DATETIME in the server's local time zone. Parse "2026-03-01 00:00:00" with `new Date()` on a machine east of UTC, store it as UTC, and the expense moves to February. Keep calendar dates as `YYYY-MM-DD` strings, and add a parity case for an expense dated just after midnight.

**Auth differences** hide because the two apps check permissions in different places. The legacy app used PHP sessions and an `is_manager` column. The new one verifies Firebase ID tokens on the server. The map's H3 rule is a real gap: the old server let managers approve their own expenses, and only the UI stopped them. Write a parity case for each role, as owner and as non-owner, for every action.

## Prove parity, then keep both apps running until the numbers agree

"The tests pass" is necessary, not sufficient. Before you switch anyone over, prove parity three ways: behavior, screens and data.

**Behavior** is the parity suite. Every case passes, and every remaining difference is listed under Intentional differences and approved.

**Screens** come next. Chapter 3 connected the Playwright MCP server, which lets Claude drive a real browser. Ask it to look at both apps with the same seeded data:

```text
# Prompt
Use the Playwright MCP server. Log in to the legacy app at
http://localhost:8081 and the new app at http://127.0.0.1:5000
as the same manager. Open the approvals queue in both. Take a
screenshot of each and list every difference in data, sort order,
labels, and empty or error states. Don't fix anything yet.
```

Some differences are expected, like a new layout. Others are bugs, like a different sort order or a missing rejection reason. Fix the bugs. Then turn each important difference into a Playwright end-to-end test, so it stays fixed (Chapter 7 shows how).

**Data** is the last proof, and the one finance will ask about. Your migration script copies MySQL rows into Firestore documents. Then a reconciliation compares the two sides by group: row counts and money totals per status and currency. Get the legacy totals from MySQL as exact decimals:

```bash
mysql acme_legacy --batch -e "
  SELECT status, currency, COUNT(*) AS n,
         SUM(CAST(amount AS DECIMAL(12,2))) AS total
  FROM expenses
  GROUP BY status, currency" > migration/legacy-totals.tsv
```

Ask Claude to write `migration/reconcile.ts`. It reads that file, sums the migrated Firestore documents the same way, parses the legacy totals with `legacyAmountToCents`, and prints one line per group:

```text
status    currency  legacy_n  new_n  legacy_cents  new_cents  ok
approved  USD           4112   4112      38104220   38104220  yes
approved  EUR            603    603       4880315    4880315  yes
rejected  USD            211    210        190450     189950  NO
```

Every row must say yes. A NO is never "close enough." Here, one rejected expense is missing. Ask Claude to find it by legacy ID. It turns out to have a NULL currency, which the migration script skipped without a word. Make the script fail loudly on bad rows, fix the source data or the mapping, and run the whole migration again.

Then keep both apps running side by side. A simple, safe cutover for Acme looks like this:

1. Rehearse: migrate a copy of production nightly and reconcile it, until three runs in a row are clean.
2. Pilot: move one team to the new app while everyone else stays on the old one.
3. Freeze: make the legacy app read-only, run the final migration, and reconcile it.
4. Switch: point everyone at the new app. Keep the legacy app read-only for a few weeks, for lookups and disputes.
5. Retire: archive `legacy/` and `migration/` once nobody has needed them for a full reporting cycle.

The old app is your oracle until the very end. Don't switch it off the moment the new one looks finished. It is the only thing that can settle the argument "but it used to do this."

## Dos and don'ts

| Do | Don't |
| -------------------- | -------------------- |
| Have Claude write a migration map, then review it line by line yourself. | Start converting screens before anyone has listed the hidden rules. |
| Build parity tests that run against both apps before you translate code. | Test the new app only against what you believe the old one does. |
| Convert one screen with its endpoints and data at a time. | Migrate the database, then the API, then the UI, as separate big bangs. |
| Write every deliberate behavior change in the map before you make it. | Let Claude "fix" legacy bugs silently while it converts. |
| Parse legacy money from two-decimal strings into integer cents. | Multiply a legacy float by 100 and hope it rounds correctly. |
| Reconcile counts and totals per group until every row matches. | Accept a reconciliation that is off by "only" one row or one cent. |
| Keep the old app running read-only until parity is proven. | Switch off the legacy system the day the new one looks done. |

## Try it on Acme Expenses

1. Ask Claude, in plan mode, to inventory the legacy approve flow (`queue.php`, `approve.php` and the approvals screen) into `migration/map.md`. Check every hidden rule it lists against the PHP source. Look hard for the self-approval gap.
2. Write five parity cases for slice 2: a valid save, a missing amount, a negative amount, editing a submitted expense, and editing a rejected one. Record them from the legacy app and run the suite. All five "new app" tests should fail.
3. Convert slice 2 with the seven-step workflow until all five cases pass. Then try to break it. Ask Claude to change the rejected-expense behavior, and confirm that a parity test fails.
4. Run the reconciliation on a seeded database that includes one row with a NULL currency. Make sure your migration script stops on that row instead of skipping it.

## Remember

> **In a migration, the old app's behavior is the spec, so build the judge before you translate a line.**
>
> - Map the hidden rules, then pin each one with a parity case.
> - Convert in slices; every behavior change goes on the list first.
> - Reconcile counts and money to the cent before you switch.
>
> *From The Principles:* Define "good" before you build; Change one thing and measure it.
