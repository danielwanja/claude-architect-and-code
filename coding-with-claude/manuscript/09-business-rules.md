# Chapter 9. One Business Rule, Every Layer

*A business rule is only real if every path through your system obeys it. This chapter adds one new rule to Acme Expenses and walks it through every layer: one implementation in shared code, enforcement on the server and in Security Rules, an explanation in the UI, an audit trail, and a rollout that doesn't strand the expenses already in flight.*

A bank's internal tools team got a new policy from Risk: card-dispute refunds over a set amount needed a second sign-off. The team added a check to the refund form and another to the refund endpoint. Both had tests. The change shipped on a Tuesday.

Three months later, an internal audit found refunds over the limit with a single signature. Nobody had cheated. The nightly batch import wrote refunds straight to the database. An old admin "fix-up" screen did too. The rule lived in two of the four paths that could create a refund, and nobody had made a list of the paths. The fix was small. The conversation with the auditors was not.

## Give the rule one home and one job per layer

Here is Acme's new rule: **an expense over $2,500 needs a second approval from Finance after the manager approves it.** It sounds like one `if` statement. In practice it touches the status flow, the approval route, Chapter 8's bulk approve, Security Rules, the screen, notifications, exports and the audit trail.

The status flow gains one state: `draft → submitted → awaiting_finance → approved | rejected → exported`. That makes three tiers, all on `amountBase`:

- **Up to $75:** approved automatically at submission, with no approval steps at all. About 1 in 20 is flagged `spotCheck: true` for the manager to review after the fact. This tier doesn't change.
- **Over $75, up to $2,500:** the manager approves, exactly as before.
- **Over $2,500:** the manager approves, then Finance. This is the new tier.

The rule gets one implementation, in `packages/shared/src/rules`. Every other layer has a job relative to it, and only some of those jobs are enforcement.

| Layer | Job | For the Finance rule |
| -------------- | ---- | ---------------------- |
| `packages/shared` rule | Decides | `checkApproval()` returns the step and next status |
| API service | Enforces | Calls `checkApproval()` in a transaction |
| `firestore.rules` | Enforces | Clients can't write status or approvals |
| Web UI | Explains | Says "Finance approves after you" |
| Trigger, emails | React | Send messages based on status |
| Exports, partner API | Trust | Only `approved` leaves the system |

The split follows a principle from the companion book: enforce, don't request. The UI can hide a button, but anyone with a token can call the API without your UI. So the server and the rules enforce. The UI only explains, and it explains using the same shared code, so its words match what the server will do.

Security Rules need care. They can't import your TypeScript, so you can't call `checkApproval()` from `firestore.rules`. Don't copy the arithmetic into rules. Have the rules guard the *result* instead: no client may write `status` or an approval record, and Finance may read its queue. The decision itself happens in one place.

Remember which door each layer guards. Security Rules check requests from the client SDKs. The Admin SDK on the server bypasses them. So the rules stop a browser from writing `status: "approved"`, but they do nothing about a careless server route. Server code obeys the rule only because it calls `checkApproval()`. That's why the impact search below hunts for every server path that changes an expense's status, not only the obvious route.

## Find every place the old rule is assumed

The old rule baked in an assumption: one manager approval means approved. That assumption hides in places a text search for "approve" won't find. Before you change anything, have Claude map them.

The built-in Explore subagent is a good fit. It is fast and read-only, and it does its searching in its own context, so the main session gets a summary instead of a hundred grep results. Explore starts without CLAUDE.md, so say what matters in the prompt. Then have the main session write the findings to a file, since Explore can't edit.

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

On Acme, a list like this comes back:

- The `Status` enum in `packages/shared` and every `switch` over it, including the status badge.
- The single-approve route and Chapter 8's bulk path. Bulk needs a new outcome, `sent_to_finance`, because "approved" would be a lie for a $3,000 expense.
- The "your expense was approved" email, which fires on the manager's approval today.
- The export job, which filters on `approved`. It's correct, but now it is load-bearing.
- `openapi.yaml`, where the status enum gains a value. Chapter 6 covers whether that's a safe, additive change for partners.
- A report that compares `amount` with a dollar figure, which is wrong for foreign-currency expenses.
- Test fixtures that build a "fully approved" expense in one step.
- Chapter 7's `approve.test.ts`, which seeds no `settings/approval` document. Once missing settings fail closed (below), its manager approval lands in `awaiting_finance`. Seed the settings in `beforeEach`, and delete the expense's `approvals` between tests, because records are written with `tx.create`.

Read that file yourself before anything else happens. Delete false alarms, add what you know that the search couldn't, and commit it. It becomes the outline of your plan: in plan mode, ask Claude to turn each checklist line into a step with a test. When the pull request is ready, the reviewer ticks the same list.

Then let the compiler find the rest. This chapter changes `checkApproval()` from `(approver, expense)` to a single input object that also carries the expense's approvals and the approval settings. Chapter 7's `canApprove()` wrapper changes with it. Every caller stops compiling until it passes the new inputs, and `npm run typecheck` prints the list. A search can miss a caller. The compiler can't.

## Write the tests before the rule

The rule has sharp edges: a boundary, a currency question and a separation-of-duties question. Pin them in tests first, review them, commit them, and only then let Claude implement. Chapter 7 covers the workflow and how to stop Claude from editing locked tests.

```ts
// packages/shared/src/rules/approval.test.ts (excerpt)
const settings = { financeThresholdBase: 250_000, financeStep: true };

test.each([
  [7_500, []], // auto-approved at submission
  [7_501, ["manager"]],
  [249_999, ["manager"]],
  [250_000, ["manager"]],
  [250_001, ["manager", "finance"]],
])("amountBase %i needs %j", (amountBase, steps) => {
  const e = { amountBase, status: "submitted" as const };
  expect(requiredSteps(e, settings)).toEqual(steps);
});

test("one person can't give both approvals", () => {
  const result = checkApproval({
    approver: managerInFinance,
    expense: expense({ amountBase: 300_000, status: "awaiting_finance" }),
    approvals: [approvalBy(managerInFinance, "manager")],
    settings,
  });
  expect(result).toEqual({ ok: false, reason: "already_approved_by_you" });
});
```

Exactly $2,500.00 (250,000 cents) needs only the manager, because the rule says "over." Write that down in the test name and in the spec, because someone will ask. Add cases for an expense in euros whose converted `amountBase` crosses the line while its `amount` doesn't. Add a Finance user trying to approve their own expense, and a Finance user trying to go before the manager.

Rules tests come next, in `tests/rules/`: a Finance user can read an expense in `awaiting_finance`; nobody's client can write to an approval record; a manager's client can't set `status`. API tests run in the emulator: a $3,000 approval lands in `awaiting_finance`, Finance's approval moves it to `approved`, and two approval records exist. Run them with `npm run test:emu` and watch them fail.

Now the rule. It's short because each line is one decision.

```ts
// packages/shared/src/rules/approval.ts (excerpt)
export function requiredSteps(
  e: Pick<Expense, "amountBase" | "status">, s: ApprovalSettings,
): ApprovalStep[] {
  // No amountBase yet (not submitted): fail closed, as if over the line.
  const amountBase = e.amountBase ?? Number.POSITIVE_INFINITY;
  if (isAutoApproved(amountBase)) return []; // approved at submission
  const needsFinance = e.status === "awaiting_finance" ||
    (s.financeStep && amountBase > s.financeThresholdBase);
  return needsFinance ? ["manager", "finance"] : ["manager"];
}

export function checkApproval(input: ApprovalInput): ApprovalDecision {
  const { approver, expense, approvals, settings } = input;
  if (approver.uid === expense.ownerId) return deny("cannot_self_approve");
  if (!PENDING.includes(expense.status)) return deny("not_pending");
  if (approvals.some((a) => a.approverId === approver.uid)) {
    return deny("already_approved_by_you");
  }
  const steps = requiredSteps(expense, settings);
  const done = new Set(approvals.map((a) => a.step));
  const step = steps.find((s) => !done.has(s));
  if (!step) return deny("already_approved");
  if (step === "manager" && !approver.team.includes(expense.ownerId)) {
    return deny("not_your_report");
  }
  if (step === "finance" && !approver.isFinance) return deny("not_finance");
  const last = step === steps[steps.length - 1];
  return { ok: true, step, nextStatus: last ? "approved" : "awaiting_finance" };
}
```

Two details in `requiredSteps()` are easy to miss. An expense with no `amountBase`, such as one that was never submitted, fails closed: it needs Finance rather than skipping it. And the auto-approved tier returns no steps. Those expenses are already `approved`, so `checkApproval()` refuses them with `not_pending` before it ever asks for a step. The one exception is a small expense submitted before auto-approval existed: it's still `submitted`, but it has no steps left, so the answer is `already_approved`.

The new reasons go into the shared `DenyReason` enum. Chapter 8's summary screen maps every reason to a sentence through a `Record`, so `npm run typecheck` now fails until the new reasons have copy. That's the system working.

## Enforce on the server and in the rules, and record who approved

The API is where the rule bites for every caller. The single-approve route and the bulk path both do the same thing inside one Firestore transaction: read the expense, its `approvals` subcollection and the settings; call `checkApproval()`; and, if the answer is yes, call one write helper.

```ts
// apps/api/src/services/approvals.ts (excerpt)
export function applyApproval(
  tx: Transaction,
  ref: DocumentReference,
  { approver, expense, settings, via }: ApplyInput,
  decision: ApprovedDecision,
): void {
  tx.create(ref.collection("approvals").doc(decision.step), {
    step: decision.step,
    approverId: approver.uid,
    decidedAt: FieldValue.serverTimestamp(),
    amountBase: expense.amountBase ?? null, // Firestore rejects undefined
    financeThresholdBase: settings.financeThresholdBase,
    via, // "single" | "bulk"
  });
  tx.update(ref, {
    status: decision.nextStatus,
    // The partner API (Chapter 6) lists approved expenses by approvedAt.
    ...(decision.nextStatus === "approved"
      ? { approvedAt: FieldValue.serverTimestamp() } : {}),
  });
}
```

In Chapter 8, `applyApproval` took only the approver and a `via` label. Now it also needs the expense, the settings and the decision, so its signature changes and `npm run typecheck` points at both callers. Two lines guard against quiet breakage. The Admin SDK rejects `undefined` values, so a missing `amountBase` is written as `null`. And the final step still sets `approvedAt`, because Chapter 6's partner API orders by it and requires it.

Chapter 8's `planBulkApproval()` changes too. The service now needs each decision's `step` and `nextStatus` to call `applyApproval()`. So the plan takes the settings and each expense's approvals, and returns a result for the manager plus the decision for the service:

```ts
// packages/shared/src/rules/bulk-approve.ts (excerpt, after this chapter)
const check = checkApproval({ approver, settings, ...candidate });
if (!check.ok) {
  return { result: { expenseId, outcome: "skipped", reason: check.reason } };
}
// "approved" would be a lie for an expense that still needs Finance.
const outcome = check.nextStatus === "approved"
  ? "approved" : "sent_to_finance";
return { result: { expenseId, outcome }, decision: check };
```

The service loops over the plans, calls `applyApproval()` for each one that has a `decision`, and returns only the results. That record is the audit trail, and three details make it trustworthy. The document ID is the step, and `tx.create` fails if it already exists, so two racing managers can't both approve the same step. Each record snapshots the amount and the threshold in force when the decision was made. If Finance raises the threshold next year, old records still explain themselves. And clients can never write approval records, which the rules make explicit:

```text
// firestore.rules (excerpt)
function isFinance() {
  return request.auth != null && request.auth.token.finance == true;
}

match /expenses/{id} {
  allow read: if request.auth != null
    && (resource.data.ownerId == request.auth.uid
        || request.auth.token.role == "manager"
        || (isFinance() && resource.data.status == "awaiting_finance"));
  allow update, delete: if false; // approvals go through the API

  match /approvals/{step} {
    allow read: if request.auth != null
      && (request.auth.token.role == "manager" || isFinance());
    allow write: if false; // server-only, append-only
  }
}
```

The `finance` custom claim marks Finance users. The Firebase MCP server's `update_user` tool can set a custom claim, which is handy for seeding test users in the emulator. In production, set roles through whatever admin path your team already reviews.

Notifications react to the rule; they don't apply it. Today Acme sends "your expense was approved" when the manager approves. After this change, that message is wrong for anything over $2,500. Send messages from status transitions instead. Cloud Functions for Firebase has `onDocumentUpdated` next to the `onDocumentCreated` trigger Acme already uses. In it, compare the status before and after: `submitted` to `awaiting_finance` tells Finance there's work, and anything to `approved` tells the employee. The trigger reads the status the server wrote. It never recomputes the threshold.

The UI explains and never decides. On the approval screen, it imports `requiredSteps()`, reads the settings through a new `useApprovalSettings` query, and shows a line such as "Over $2,500: Finance approves after you." It doesn't hide the approve button or block the request on its own math. If the UI and the server ever disagree, the server wins, and the UI shows the server's reason. The Finance queue needs no fetching code of its own. It's the same Pending approvals screen on `usePendingApprovals`, because the API returns only what the signed-in user may approve. Finance's approval goes through `useApprove`, whose `onSuccess` invalidates `approvalKeys.all`, so the queue refreshes on its own. Rejections deserve the same audit treatment as approvals. Add them to the impact checklist if they aren't recorded yet.

## Keep the number in config and the switch in a flag

Not everything about a rule belongs in code. Split it this way:

- **Config:** the threshold. Finance will change it, and if Acme ever serves several companies, each will want its own.
- **Code:** that a second step exists, the order of steps, "over" versus "at or over," and that one person can't give both approvals. Changing any of these is a design change, and it deserves a pull request and tests.

Acme keeps the threshold in the `settings/approval` Firestore document. The $75 auto-approval line stays in code, in the same constant as the receipt rule, because changing it changes what needs a receipt. You could use a function parameter such as `defineInt` from `firebase-functions/params`, but a parameter changes only at deploy time, and rules can't see it. A Firestore document can change at runtime, by an admin, without a deploy. That makes it convenient, and also dangerous. So treat the settings document like code:

1. Validate it with a Zod schema every time the server reads it: an integer number of cents, above zero.
2. Fail closed. If the document is missing or invalid, require Finance rather than skip it.
3. Deny client writes to `settings/*` in `firestore.rules`. Changes go through an admin route that records who changed what, and when.

The rollout switch lives in the same document: `financeStep: true | false`. Ship the code with the flag off. The new path is dormant, but every test runs with both values. Turn it on in the emulator, then in staging, then in production. Once it has been on for a full release cycle, delete the flag and its tests. Old flags are debt.

Now ask the question Claude's first plan didn't answer: **what happens if you turn the flag off while expenses are waiting for Finance?** In an early draft of `requiredSteps()`, the answer was bad. With the flag off, an expense in `awaiting_finance` needed only the manager step, which was already done, so nobody could approve it. It was stuck. That's why the code above keeps the Finance step for anything already in `awaiting_finance`. Add the test: flag off, expense awaiting Finance, Finance can still approve it. Rollback has to be as safe as rollout.

```text
# Prompt
Here is the rule and its tests. List every state an expense can be in
when financeStep flips from true to false, and from false to true.
For each, say what checkApproval() returns and whether the expense can
still reach approved or rejected. Flag any state that gets stuck.
```

## Backfill what's in flight, then walk the layer checklist

The new code reads approval records. Expenses approved last month don't have any. They have the old `approvedBy` and `approvedAt` fields. The audit view would show them as approved by nobody. Backfill those records before you turn the flag on.

There's also a policy question that code can't answer. What about expenses over $2,500 that a manager approved yesterday and that haven't been exported yet? Grandfather them, or send them back to Finance? Ask Finance. Write the answer in the spec. Then have Claude write the script, with these properties:

- Dry run by default, with a flag to apply.
- Safe to run twice, by using the step as the record ID.
- Counts printed before and after, so you can reconcile.

```ts
// scripts/backfill-approvals.ts (excerpt)
const apply = process.argv.includes("--apply");
const snap = await db.collection("expenses")
  .where("status", "in", ["approved", "exported"]).get();

let created = 0;
let skipped = 0;
let auto = 0;
for (const doc of snap.docs) {
  const e = doc.data();
  // Auto-approved expenses never had a manager step: nothing to backfill.
  if (e.approvedBy === "auto") { auto++; continue; }
  const ref = doc.ref.collection("approvals").doc("manager");
  if ((await ref.get()).exists) { skipped++; continue; }
  if (apply) {
    await ref.create({ step: "manager", approverId: e.approvedBy,
      decidedAt: e.approvedAt, via: "backfill" });
  }
  created++;
}
console.log({ apply, scanned: snap.size, created, skipped, auto });
```

Run it against the emulator first, with a copy of realistic data loaded through `firebase emulators:start --import=./seed-data`. Then a human runs it in production, dry run first. Checkpoints can't undo changes to remote systems such as a production database, so don't hand that step to an unattended session.

Last, walk every layer before you call the rule done. Paste this into the pull request description:

```markdown
- [ ] Rule implemented once in packages/shared/src/rules
- [ ] Boundary, currency and separation-of-duties tests pass
- [ ] Auto-approved tier (up to $75) still needs no steps
- [ ] All checkApproval() and canApprove() callers updated
- [ ] Single and bulk approval both call applyApproval()
- [ ] firestore.rules: no client writes to status or approvals
- [ ] Rules tests cover the Finance queue (npm run test:emu)
- [ ] UI explains the second step; server reasons have copy
- [ ] Emails and the trigger fire on the right status
- [ ] Export job and partner API still see only approved
- [ ] openapi.yaml regenerated; status enum change reviewed
- [ ] Settings validated with Zod; missing settings fail closed
- [ ] Flag tested on and off, including the flip mid-flight
- [ ] Backfill dry run reconciled; prod run done by a human
- [ ] End-to-end test: manager, then Finance (npm run test:e2e)
```

The [Security Rules unit-testing guide](https://firebase.google.com/docs/rules/unit-tests) covers the rules tests in depth. The [subagents docs](https://code.claude.com/docs/en/sub-agents) describe Explore and how to write your own read-only searcher. The [Functions configuration guide](https://firebase.google.com/docs/functions/config-env) covers parameters and secrets.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Implement the rule once in `packages/shared/src/rules`. | Re-implement the check in a component or a route. |
| Enforce on the server and in Security Rules. | Rely on a hidden button to keep anyone out. |
| Have the UI explain the rule using the shared code. | Let the UI make its own decision about the amount. |
| Run an impact search and let the compiler find callers. | Trust a single text search for "approve." |
| Snapshot the threshold in every approval record. | Leave the audit trail to depend on today's settings. |
| Keep the threshold in validated config that fails closed. | Let a missing settings document skip the Finance step. |
| Test the flag flipping both ways with expenses in flight. | Assume rollback is just turning the flag off. |

## Try it on Acme Expenses

1. Run the impact-search prompt on your copy of Acme. Compare the checklist with the list in this chapter, and find one place neither of them caught.
2. Write the boundary tests for 249,999, 250,000 and 250,001 cents, plus a euro expense that crosses the line only after conversion. Commit them before any rule code exists, and confirm `npm test` fails for the right reason.
3. Add a rules test proving that a Finance user's client can't create a document in `expenses/{id}/approvals`. Run it with `npm run test:emu`.
4. Ask Claude to write the backfill script in dry-run mode. Load emulator data with a few old approved expenses, run it twice, and check that the second run creates nothing.

## Remember

> **A rule lives in one place, is enforced where callers can't skip it, and is only explained in the UI.**
>
> - Map every path that assumes the old rule before you change it.
> - Record who approved what, with the numbers that applied at the time.
> - Ship dark behind a flag, backfill what's in flight, and test the rollback.
>
> *From The Principles:* Enforce, don't request; Say it out loud, and write it down.
