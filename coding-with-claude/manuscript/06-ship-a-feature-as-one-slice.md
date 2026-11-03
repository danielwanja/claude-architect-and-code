# Chapter 6. Ship a Feature as One Slice

*Take one user outcome from spec to pull request through every layer, with Claude holding the whole feature in view. When the change is a rule that many places already assume, the second half shows how to find every one of them first.*

**You'll set up:** a slice spec and a saved plan in `docs/slices/`, a path-scoped rules file for one specialist's layer, an impact file for a rule change, and a layer checklist in the PR.

At an agency building a store-operations app for a retail chain, Priya owned the React screens and Marcus owned the API. For "bulk archive old price tags," Marcus returned per-item results with a `failed` array. Priya's screen saw a 200 and showed "All done." Both halves had green tests.

Some archives failed quietly, and wrong prices stayed on the shelf for a week. The fix took ten minutes. Finding it took days, because the bug lived between two people. On the next feature, one developer took it from the database to the button, with Claude Code holding the whole feature in view.

## When to use this playbook

Use it when one user outcome crosses layers: data, access rules, shared logic, API, client, screen, tests and docs. Skip it for a change you can describe in one sentence. Use the second half when you change a rule, constant or status that many places already assume.

Split a feature by layer and every boundary becomes a handoff where assumptions drift:

- A field is named one way on the server and another way in the client.
- The screen allows 20 items and the server checks for fewer than 20.
- The server returns an error reason that the screen never shows.
- Nobody writes the end-to-end test, because each half tested its own part.

One session that writes the schema, then the route, then the screen reads the real schema at every step. That works only if the slice is small and defined in a file.

## The moves at a glance

1. Write the slice spec before you open a session.
2. Turn the spec into an ordered plan, and check it four ways.
3. Build bottom-up, one layer per step, with a check at each.
4. When the change is a rule, map every place it lives, and let the compiler find the rest.
5. Ship a rule change dark, and backfill with a human at the controls.
6. Finish with a fresh review and a pull request that tells the story.

## Write the slice spec before you open a session

A slice spec is one page that says what "done" means for one user outcome. It tells Claude what to build and your reviewer what to check. Copy Appendix D's template to `docs/slices/TEMPLATE.md`.

Use it when you know the outcome but not every edge. Have Claude interview you and write the spec (Chapter 2):

```text
# Prompt
I want managers to bulk-approve up to 20 expenses. Interview me one
question at a time until you can fill in every section of
docs/slices/TEMPLATE.md. Ask about edge cases, errors and limits.
Then write docs/slices/bulk-approve.md. Don't touch any code.
```

Edit what comes back. Here is an excerpt of Acme's result, `docs/slices/bulk-approve.md` at tag `ch06`:

```markdown
## Outcome
A manager approves up to 20 pending expenses from their team in one
action, instead of opening each one.
## Acceptance criteria
- Expenses that fail the rule are skipped, not fatal. The manager
  sees which ones and why.
## Layers touched
shared (schema, rule), firestore.rules (tests only), api (route,
service), openapi.yaml, web (client call, Pending approvals), e2e.
## UI states
Empty, selecting (count shown), over limit, confirming, submitting,
done ("12 approved, 1 skipped" plus reasons), error (nothing
changed, retry).
## Out of scope
Bulk reject. Select-all across pages. Finance second approval
(separate slice). Email notifications for bulk actions.
```

Each section earns its place:

- **Outcome** keeps the slice to one thing a user can do.
- **Acceptance criteria** become test names almost word for word.
- **Layers touched** is a fence: if the plan edits a file outside it, ask why.
- **UI states** is where handoff bugs hide.
- **Out of scope** stops a helpful agent from also building bulk reject.

Commit the spec on its own, as the slice's first commit.

### Keep the slice small enough to review

A good slice has one user outcome and can be reviewed in under an hour. Split it when you see any of these:

- The Outcome needs the word "and."
- Two screens change that a user would never use together.
- The plan needs a backfill with its own risk.
- Planning took more than one restart.

Split by user outcome, never by layer: "the back-end half" is the price-tag bug waiting to happen.

**In your repo:** copy the Appendix D template into `docs/slices/` and spec your next feature with the interview prompt.

## Turn the spec into an ordered plan, and check it four ways

Start a fresh session so the only context is the spec and the code, and start in plan mode (Chapter 2). Use it when the spec is committed:

```text
# Prompt
/plan Read docs/slices/bulk-approve.md and the files it touches:
packages/shared/src/rules/approval.ts, apps/api/src/routes/expenses.ts,
apps/api/src/services/approvals.ts, firestore.rules and
apps/web/src/. Plan the slice bottom-up, one step per layer.
For each step, list the files, the tests you will write first, and
the command that proves the step. Map every acceptance criterion to a
test. List your assumptions and open questions at the end.
```

Check the plan four ways:

1. **Order.** Shared code, then access rules, API, client, screen, end to end.
2. **Coverage.** Every acceptance criterion maps to a named test.
3. **Fences.** Nothing outside "Layers touched." A refactor "while it's there" gets trimmed.
4. **Open questions.** Good plans surface real decisions. Claude asked whether one bad ID should fail the batch; the spec already said skip.

Then ask Claude to save the approved plan as `docs/slices/bulk-approve.plan.md`. A fresh session, or a teammate, can start from the spec and the plan instead of from memory.

**In your repo:** save your next approved plan next to its spec, and start the build session from both files.

## Build bottom-up, one layer per step

Each layer consumes the one below it. Build the screen first and you invent the response shape. Build the shared contract first, and every layer above compiles against real types.

| Step | Layer | Acme example | Proof before moving on |
| --- | --- | --- | --- |
| 1 | Shared contract and rule | schema, `planBulkApproval` | `npm test`, `npm run typecheck` |
| 2 | Access rules | clients can't approve | `npm run test:emu` |
| 3 | API and contract | service, route, `openapi.yaml` | `npm run test:emu` |
| 4 | Client | `useBulkApprove` hook | `npm test`, `npm run typecheck` |
| 5 | Screen | Pending approvals states | `npm test`, `/verify` |
| 6 | End to end | manager approves three | `npm run test:e2e` |

Use it for every step, changing only the number. Write the tests first and lock them (Chapter 4):

```text
# Prompt
Do step 1 of the plan only. Write the tests first and run npm test to
show they fail for the right reason. Then implement until npm test
and npm run typecheck pass. Paste the output, then stop so I can
review the diff.
```

Then watch for these as you climb:

- **The client step** tempts Claude to hand-roll a `fetch` in a `useEffect`. Name the house libraries in the prompt (Chapter 7).
- **The API step** regenerates the contract. Read that diff yourself (Chapter 8).
- **The screen step** needs eyes. Run `/verify` so Claude runs the app and walks every UI state in the spec.
- **A long session** drifts. Use `/compact Focus on the bulk-approve plan`, or start fresh from the two files.

The finished code for each step is in the repo at tag `ch06`.

### Make the compiler catch cross-layer drift

The summary screen says why each skipped expense was skipped. Look for this in Claude's output:

```tsx
// apps/web/src/approvals/BulkApproveSummary.tsx (excerpt)
type SkipReason = NonNullable<BulkApproveResult["reason"]>;

const reasonCopy: Record<SkipReason, string> = {
  cannot_self_approve: "You can't approve your own expense.",
  not_pending: "It's no longer waiting for approval.",
  // ...
};
```

`Record<SkipReason, string>` needs a sentence for every reason the server can send. Add a reason and `npm run typecheck` fails until someone writes the copy. Shared constants work the same way: the screen imports the server's `MAX_BULK_APPROVE`.

### When a layer fights back

If a step won't go green and Claude's next "fix" loosens the test, press `Esc`. After two failed corrections, `/clear` and rewrite the prompt (Chapter 2). Often the plan is wrong, not the code: fix the spec or plan file, commit, and resume from the broken step.

Checkpoints don't undo shell or remote changes; git does (Chapter 2). Data your tests wrote to the emulator stays put, so clear it before you retry.

**In your repo:** find one list of values a screen must handle, and type it with `Record` so a new value fails the build.

## When the change is a rule, find every place it lives first

A bank's tools team added a second sign-off for large refunds to the form and the endpoint. An audit later found single-signature refunds from a nightly import and an old admin screen. Nobody had listed the paths.

Acme's new rule: **an expense over $2,500 needs Finance's approval after the manager's.** It sounds like one `if`, but it touches every layer.

### Give the rule one home and one job per layer

The rule gets one implementation, in shared code. Every other layer has one job:

| Job | Layer | Acme example (the Finance rule) |
| --- | --- | --- |
| Decides | Shared rule | `checkApproval()` returns the step and next status |
| Enforces | API service, access rules | a transaction; clients can't write status |
| Explains | UI | "Finance approves after you" |
| Reacts | Triggers, emails | messages on status changes |
| Trusts | Exports, partner API | only `approved` leaves the system |

The UI explains; the server enforces. Anyone with a token can skip your UI. Access rules can't import your TypeScript, so they guard the result, not the arithmetic: no client may write `status`.

### Map every place the old rule is assumed

The old rule assumed one manager approval means approved. The built-in Explore subagent searches in its own context and returns a summary. It starts without `CLAUDE.md`, so state the house rules. Use it before you change a rule other code relies on:

```text
# Prompt
Use the Explore subagent. Find every place that assumes an expense is
fully approved after one manager approval. Money is integer cents;
the rule must use amountBase (USD), not amount. Search code, tests,
fixtures, firestore.rules, openapi.yaml, the onDocumentCreated
trigger, email templates, the export job and docs. Look for the
"approved" status literal, every checkApproval() caller, switch
statements over status, and comparisons on amount. Then write the
findings to docs/rules/finance-approval-impact.md as a checklist:
file, what it assumes, what must change. Edit nothing else.
```

Explore can't edit; the main session writes the file. Acme's list included:

- The `Status` enum and every `switch` over it.
- Bulk approve, which needs a `sent_to_finance` outcome.
- The "approved" email, which fires on the manager's approval.
- Any comparison of `amount`, not `amountBase`, with a dollar figure.
- Fixtures that build a "fully approved" expense in one step.

Delete false alarms, add what you know, and commit it. It becomes the plan and the reviewer's list.

### Let the compiler find the callers you missed

A search can miss a caller; the compiler can't. Use it when a rule needs new inputs:

```text
# Prompt
Change checkApproval() in packages/shared/src/rules/approval.ts to
take one input object: approver, expense, its approvals and the
approval settings. Run npm run typecheck and paste the output. List
every caller it reports, with the change each one needs, and add
any that are missing to docs/rules/finance-approval-impact.md.
Don't fix the callers yet.
```

### Pin the edges in tests first

Exactly $2,500.00 needs only the manager, because the rule says "over." A euro expense can cross the line in `amountBase` but not in `amount`. Write and lock these tests first (Chapter 4). Use it when the tests are the spec:

```text
# Prompt
Write Vitest tests for a new rule in packages/shared/src/rules: an
expense over $2,500 needs Finance approval after the manager approves.
Use a table of cases, including exactly $2,500 and $2,500.01.
Run them and show me that they fail. Don't write the implementation.
```

**In your repo:** pick one constant or status your code assumes in many places, and run the impact prompt on it.

## Ship a rule change dark, and backfill with a human at the controls

Put the threshold in config, because Finance will change it. Keep the rest in code: the second step, its order, "over" versus "at," and that one person can't give both approvals.

Acme's threshold lives in a settings document an admin can change without a deploy. Treat that document like code:

1. Validate it with a schema every time the server reads it.
2. Fail closed: if it's missing or invalid, require Finance.
3. Deny client writes; changes go through an admin route that logs who changed what.

The rollout flag, `financeStep`, lives there too. Ship with it off, test both values, and turn it on one environment at a time. Delete it after a release.

Ask what Claude's first plan missed. In an early draft, turning the flag off stranded expenses already waiting for Finance. Use it before a flag flips in production:

```text
# Prompt
Here is the rule and its tests. List every state an expense can be in
when financeStep flips from true to false, and from false to true.
For each, say what checkApproval() returns and whether the expense can
still reach approved or rejected. Flag any state that gets stuck.
```

Old approved expenses have no approval records. Have Claude write a backfill script that is a dry run by default, safe to run twice, and prints counts before and after. Run it on the emulator first. Checkpoints can't undo a remote database, so a human runs it in production.

**In your repo:** before your next risky rule change, put its switch in config and run the flip-both-ways prompt.

## What to enforce

The server and access rules enforce the rule; the UI only explains it (the jobs table above). Specialists add their own layer with a path-scoped rules file, which loads only when Claude touches matching files (Chapter 3). Acme's `.claude/rules/security-rules.md` puts the security reviewer's standards into every slice that edits the rules:

```markdown
---
paths:
  - "firestore.rules"
  - "tests/rules/**/*.ts"
---

# Security Rules
- Clients never write status, approvedBy or approvedAt.
- Every rules change comes with a test in tests/rules/.
```

Route each layer's files to its specialist for review, and merge once each signs off. Every reviewer checks that access checks are no looser than before. Chapter 12 covers how whole slices change who reviews what.

**In your repo:** write one rules file with a `paths:` filter for the layer your team gets wrong most often.

## How you know it worked: a fresh review and a PR that tells the story

When step 6 is green, run the whole suite once, from the top. The layer checks proved each step; this run proves the steps agree. Then review in a fresh context (Chapter 11): `/code-review` for bugs, plus a read-only reviewer subagent pointed at the spec and the impact file.

You committed after each green step, so the history reads in order:

```text
docs(slices): add the bulk-approve spec
docs(slices): add the bulk-approve plan
feat(shared): add bulk-approve schema and planBulkApproval
test(rules): pin that clients cannot approve expenses
feat(api): add POST /api/v1/expenses/bulk-approve
feat(web): add the useBulkApprove hook
feat(web): add selection and summary to Pending approvals
test(e2e): manager bulk-approves three expenses
```

Use it when the branch is ready for review:

```text
# Prompt
Open a PR for this branch. In the description: link
docs/slices/bulk-approve.md, list each acceptance criterion with the
test that covers it, paste the final test commands and results, and
repeat the Out of scope list. Keep it under one screen.
```

Claude Code links the session to a PR it opens with `gh pr create`, so `claude --from-pr` and the PR number find it after review. For a rule change, paste this into the PR and tick each line with its evidence:

```markdown
- [ ] The rule is implemented once, in shared code
- [ ] Boundary tests pass, including the "at" and "over" cases
- [ ] Every caller of the changed function is updated
- [ ] Server and access rules enforce it; clients can't write the result
- [ ] The UI explains it with the server's reason
- [ ] The contract is regenerated and the change reviewed
- [ ] The flag is tested on and off, including a flip mid-flight
- [ ] The backfill dry run is reconciled; a human ran it in production
```

Chapter 10 covers the other end of the spectrum: one long run, landed as slices like this one.

**In your repo:** on your next PR, check the description against the diff, not only against the commit list.

## Checklist for your repo

- [ ] Keep each change to one user outcome that a reviewer can read in under an hour.
- [ ] Before you change a shared rule, map every place that assumes it, and commit the list.
- [ ] Run the full check suite once, from the top.
- [ ] Review in a fresh context: `/code-review` for bugs, plus a read-only reviewer subagent pointed at the spec.
- [ ] Check that access checks are no looser than before.
- [ ] Check the PR description against the diff, not only the commits.

## Try it

1. **On your own repo:** pick the next feature in your backlog and write its slice spec with the interview prompt. Then ask Claude in plan mode to find gaps in it before any code exists.
2. **On Acme Expenses:** spec "Managers can bulk-reject up to 20 expenses, with one shared reason," including UI states and Out of scope. Run the plan prompt and check the plan four ways.
3. **On Acme Expenses:** add `"locked_for_export"` to the `DenyReason` schema in `packages/shared/src/schemas/approval.ts` and run `npm run typecheck`. Confirm it fails until every map of reasons has copy. Then run the flag-flip prompt.

## Remember

> **One person, one spec, one session that sees every layer: ship the slice whole.**
>
> - The spec defines done; the plan orders the work; the tests prove each layer.
> - Before you change a rule, list every place that assumes it; the compiler finds the rest.
> - The UI explains; the server enforces.
>
> *From The Principles:* Start from the outcome, not the model; Define "good" before you build.
