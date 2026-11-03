# Chapter 8. Ship the Whole Slice

*This chapter shows one developer with Claude Code shipping a feature through every layer: data, Security Rules, shared rule, API, client, screen, tests and docs. You get a filled-in slice spec, a plan-mode flow, a bottom-up build with a test at each layer, and one pull request that reads like a story.*

An agency was building a store-operations app for a regional retail chain. Priya owned the React screens. Marcus owned the API. For "bulk archive old price tags," they agreed on a contract in a short doc: send a list of IDs, get back a list of results. Marcus returned per-item results with a `failed` array. Priya's screen checked the status code, saw a 200, and showed "All done." Both halves had green tests. Both developers had done exactly what the doc said.

A store manager archived forty tags. Six failed quietly, and the wrong prices stayed on the shelf for a week. The fix took ten minutes. Finding it took two days and three meetings, because the bug lived in the gap between two people. On the next feature, the team tried something different. One developer took it from the database to the button, with Claude Code holding the whole feature in view.

## Handoffs are where features break

A feature in Acme Expenses touches a lot of places. Firestore data, `firestore.rules`, a rule in `packages/shared/src/rules`, a route and a service in `apps/api`, query hooks and a screen in `apps/web`, tests at four levels, and `openapi.yaml`. Split that work by layer and every boundary becomes a handoff. Every handoff is a place where two people's assumptions drift apart.

The drift looks the same on every team:

- A field is named one way on the server and another way in the client.
- The screen allows 20 items and the server checks for fewer than 20.
- The server returns an error reason that the screen never shows.
- Nobody writes the end-to-end test, because each half tested its own part.

Shared Zod schemas in `packages/shared` remove some of this (Chapter 6 covers the contract). The rest is about attention. When one session writes the schema, then the route, then the screen, Claude reads the real schema while it writes the route. It reads both while it writes the screen. The screen imports the same `MAX_BULK_APPROVE` constant as the server, so there is no second copy of the number to get wrong. You can even make the compiler refuse to build until every server reason has words on the screen.

This is not magic. Sessions seldom run out of room now, but focus still matters: a session that holds one small slice answers better than one that holds three. A whole slice only works if the slice is small and its definition lives in a file, not in your head or in a long chat. You also stay in charge. You are the developer who owns the slice. Claude does the typing and the checking you ask for.

## Write the slice spec before you open a session

A slice spec is one page that says what "done" means for one user outcome. It tells Claude what to build, and it tells your reviewer what to check. Appendix C has a blank template. Save a copy in the repo as `docs/slices/TEMPLATE.md`, so Claude can read it.

If you'd rather talk than type, let Claude draft it. Anthropic's best-practices guide suggests having Claude interview you, write the spec to a file, and then start the build in a fresh session.

```text
# Prompt
I want managers to bulk-approve up to 20 expenses. Interview me one
question at a time until you can fill in every section of
docs/slices/TEMPLATE.md. Ask about edge cases, errors and limits.
Then write docs/slices/bulk-approve.md. Don't touch any code.
```

Edit what comes back. The draft is a starting point, and you are the one who knows what Acme's managers need. Here is the finished spec for this chapter's feature.

```markdown
# Slice: Bulk-approve expenses

## Outcome
A manager approves up to 20 pending team expenses in one action.
## Acceptance criteria
- On Pending approvals, a manager selects 1 to 20 expenses and
  approves them with one click and one confirmation.
- Each expense goes through the same approval rule as a single
  approval. Nothing is approved that a single approval would refuse.
- Expenses that fail the rule are skipped, not fatal. The manager
  sees which ones and why.
- Over 20 selected: the button is disabled and says why. The API
  rejects more than 20 IDs, or duplicate IDs, with a 400.
- Sending the same request twice approves nothing twice.
- Non-managers get a 403. Unauthenticated calls get a 401.
## Layers touched
shared (schema, rule), firestore.rules (tests only), api (route,
service), openapi.yaml, web (query hooks, Pending approvals), e2e.
## Data changes
Add approvedVia: "single" | "bulk" to approved expenses. Old
documents have no value; read them as "single". No backfill.
## Rule changes
Approval logic unchanged. Add MAX_BULK_APPROVE = 20 and
planBulkApproval(), which runs the existing checkApproval() on
each expense and keeps its reason for every skip.
## API changes
POST /api/v1/expenses/bulk-approve, body { expenseIds: string[] }.
200: { results: [{ expenseId, outcome, reason? }] }, where outcome
is "approved" or "skipped". Errors use the standard error shape.
## UI states
Empty, selecting (count shown), over limit, confirming, submitting,
done ("12 approved, 1 skipped" + reasons), error (nothing changed, retry).
## Tests
Unit: planBulkApproval cases; schema at 0, 1, 20, 21, duplicates.
Rules: a manager's client can't set status to approved.
API (emulator): happy path, mixed results, 21 IDs, 401, 403, repeat.
E2E: a manager selects three, approves, and sees the summary.
## Out of scope
Bulk reject. Select-all across pages. Finance second approval
(separate slice). Email notifications for bulk actions.
```

Each section earns its place. **Outcome** keeps the slice to one thing a user can do. **Acceptance criteria** become test names almost word for word. **Layers touched** is a fence: if the plan edits a file outside it, ask why. **UI states** is the section teams skip and then regret, because the error and empty states are where handoff bugs hide. **Out of scope** stops a helpful agent from also building bulk reject.

Commit the spec on its own. It is the first commit of the slice, and it gives the reviewer the yardstick before they see any code.

## Let plan mode turn the spec into an ordered build

Start a fresh session (or `/clear` the old one) so the only context is the spec and the code. Chapter 2 covers plan mode in depth. The short version: press `Shift+Tab` until the status bar shows plan mode, start with `claude --permission-mode plan`, or prefix a single prompt with `/plan`. In plan mode Claude reads files and runs read-only commands, but it doesn't edit your source.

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

Read the plan the way you'd read a junior colleague's design note. Check these things:

1. **Order.** Shared code first, then rules, API, client, screen, end to end. Each step should build on the one below it.
2. **Coverage.** Every acceptance criterion maps to a named test. A criterion with no test is a criterion nobody will check.
3. **Fences.** Nothing outside "Layers touched." A plan that refactors the expense list "while it's there" gets trimmed.
4. **Open questions.** Good plans surface real decisions. Here, Claude asked whether one bad ID should fail the whole batch. The spec already says skip, so the answer was quick.

Press `Ctrl+G` to edit the plan in your editor if it needs more than a sentence of feedback. When it's right, approve it. The approval menu offers **Yes, and use auto mode** or **Yes, manually approve edits**. On your first few slices, pick manual approval and watch each edit. Once you trust the loop, auto mode keeps you out of the way. The [permission modes page](https://code.claude.com/docs/en/permission-modes) lists what each mode allows today.

One more step before any code: ask Claude to save the approved plan as `docs/slices/bulk-approve.plan.md`. If the session gets long, or a teammate picks the slice up tomorrow, a fresh session can start from the spec and the plan instead of from memory.

## Build bottom-up, and prove each layer before the next

Bottom-up is not a style preference. Each layer consumes the one below it. If you build the screen first, you invent the response shape and then argue with the server about it, which is the handoff bug again. Build the shared contract first, and every layer above gets real types to compile against.

| Step | Layer | Proof before moving on |
| ----- | ------------------ | ----------------- |
| 1 | Shared schema and `planBulkApproval` | `npm test`, `npm run typecheck` |
| 2 | Rules test: clients can't approve | `npm run test:emu` |
| 3 | API service, route, `openapi.yaml` | `npm run test:emu` |
| 4 | Web `useBulkApprove` hook | `npm test`, `npm run typecheck` |
| 5 | Pending approvals screen states | `npm test`, a look in `npm run dev` |
| 6 | End-to-end flow | `npm run test:e2e` |

Drive each step with the same short prompt. Tests come first (Chapter 7 explains why and how to lock them). Then Claude implements until the step's checks pass, and it stops.

```text
# Prompt
Do step 1 of the plan only. Write the tests first and run npm test to
show they fail for the right reason. Then implement until npm test
and npm run typecheck pass. Paste the output, then stop so I can
review the diff.
```

"Paste the output" matters. Anthropic's best-practices guide asks you to have Claude show evidence rather than claim success. A green summary line you can see beats "all tests pass" in prose.

### Step 1: the contract and the rule

The schema is the contract every layer will compile against. The limit lives here once.

```ts
// packages/shared/src/schemas/bulk-approve.ts
import { z } from "../zod.js"; // like every schema file (Chapter 6)
import { DenyReason } from "./approval";

export const MAX_BULK_APPROVE = 20;

export const BulkApproveRequest = z.object({
  expenseIds: z
    .array(z.string().min(1))
    .min(1)
    .max(MAX_BULK_APPROVE)
    .refine((ids) => new Set(ids).size === ids.length,
      "expenseIds must be unique"),
});

export const BulkApproveResult = z.object({
  expenseId: z.string(),
  outcome: z.enum(["approved", "skipped"]),
  reason: DenyReason.optional(),
});
export type BulkApproveResult = z.infer<typeof BulkApproveResult>;

export const BulkApproveResponse = z.object({
  results: z.array(BulkApproveResult),
});
```

The rule itself adds no new judgment. Chapter 7's `canApprove()` answers yes or no, but a bulk result has to say *why* an expense was skipped. The reason already exists: `checkApproval()`, which `canApprove()` wraps, returns `{ ok: true }` or `{ ok: false, reason }`, and the single-approve route already sends that reason as its error code. So `planBulkApproval()` runs `checkApproval()` once per expense. That is the whole point: bulk approval can never approve something a single approval would refuse.

```ts
// packages/shared/src/rules/bulk-approve.ts
import { checkApproval, type Approver } from "./approval";
import type { Expense } from "../schemas/expense";
import type { BulkApproveResult } from "../schemas/bulk-approve";

export function planBulkApproval(
  approver: Approver,
  found: Map<string, Expense>,
  ids: string[],
): BulkApproveResult[] {
  return ids.map((expenseId) => {
    const expense = found.get(expenseId);
    if (!expense) {
      return { expenseId, outcome: "skipped", reason: "not_found" };
    }
    const check = checkApproval(approver, expense);
    return check.ok
      ? { expenseId, outcome: "approved" }
      : { expenseId, outcome: "skipped", reason: check.reason };
  });
}
```

### Steps 2 and 3: rules and the API

Acme's `firestore.rules` already deny client updates to expenses, because approvals go through the API and the Admin SDK bypasses rules. So step 2 changes no rule. It adds a test that pins the behavior: a signed-in manager's client tries to set `status: "approved"` directly and fails. That test is cheap, and it stops a future "quick fix" from opening a side door.

Step 3 puts the work in a service and keeps the route thin. One Firestore transaction reads all the expenses, plans, and writes. Either every approval in the batch lands or none does, which is what the "error (nothing changed, retry)" UI state promises.

```ts
// apps/api/src/services/approvals.ts (excerpt)
export async function bulkApprove(approver: Approver, ids: string[]) {
  const db = getFirestore();
  const refs = ids.map((id) => db.doc(`expenses/${id}`));
  return db.runTransaction(async (tx) => {
    const snaps = await tx.getAll(...refs);
    const found = new Map(
      snaps.filter((s) => s.exists)
        .map((s) => [s.id, s.data() as Expense]),
    );
    const results = planBulkApproval(approver, found, ids);
    for (const r of results) {
      if (r.outcome !== "approved") continue;
      const ref = db.doc(`expenses/${r.expenseId}`);
      applyApproval(tx, ref, approver, "bulk"); // same write as single
    }
    return results;
  });
}
```

`applyApproval` is the helper the single-approve route already uses. Reusing it means both paths write the same fields. Sending the same batch twice is safe for free: the second time, every expense is already approved, so `checkApproval()` refuses it and the result says "skipped." (Chapter 6 covers idempotency for writes that aren't this lucky.)

The route validates with `BulkApproveRequest`, returns 403 for non-managers, calls the service, and parses its own response with `BulkApproveResponse` before sending it. Because CLAUDE.md says every API change updates `openapi.yaml` and its contract tests, the plan's step 3 includes running the generator in `packages/shared` and committing the new spec. Look at that diff yourself. It is the cleanest summary of what partners and agents will see.

### Steps 4 to 6: hooks, screen, end to end

Step 4 is where Claude is most tempted to hand-roll: a `fetch` in a `useEffect` and a `reload()` after the call. The House libraries section in `CLAUDE.md` (Chapter 3) rules that out, so name it in the step prompt and check the diff against it. The result is one mutation next to the existing `usePendingApprovals` hook:

```ts
// apps/web/src/queries/approvals.ts (excerpt)
/** One call for up to MAX_BULK_APPROVE; the result lists each outcome. */
export function useBulkApprove() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: bulkApprove,
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: approvalKeys.all }),
  });
}
```

`bulkApprove` in `api.ts` is one ky call, validated with `BulkApproveResponse`. Every approvals key starts with `approvalKeys.all`, so the invalidation refreshes the pending list. Because `onSuccess` returns that promise, `isPending` stays true until the fresh list lands. Acme's `QueryClient` retries queries, never mutations, which is right for a write: the spec's "retry" state leaves that choice to the manager.

Step 4's proof is a hook test on Chapter 7's helpers, with a stubbed `fetch`. Ask Claude to prove the spec's promise: after a bulk approve succeeds, the pending list has already been fetched again, and a failed one is sent once and changes nothing. The test is `apps/web/src/queries/approvals.test.tsx` at tag `ch08`.

On the screen, `usePendingApprovals` already supplies the list with its loading and error states. `useBulkApprove()` maps onto the spec's UI states: `isPending` is "submitting," `isError` is "error," and `data` holds the results for the summary. That summary is where the whole-slice approach pays off. Watch this map:

```tsx
// apps/web/src/approvals/BulkApproveSummary.tsx (excerpt)
import type { BulkApproveResult } from "@acme/shared";

type SkipReason = NonNullable<BulkApproveResult["reason"]>;

const reasonCopy: Record<SkipReason, string> = {
  cannot_self_approve: "You can't approve your own expense.",
  not_pending: "It's no longer waiting for approval.",
  not_your_report: "It belongs to someone outside your team.",
  not_found: "It no longer exists.",
};
```

`Record<SkipReason, string>` means every reason the server can send must have a sentence on screen. Add a new reason to `DenyReason` and `npm run typecheck` fails until someone writes the copy. That turns the "error nobody renders" handoff bug into a compile error. The selection bar uses `MAX_BULK_APPROVE` from the same package, so the screen explains the limit while the server enforces it.

For step 5, ask Claude to walk every state in the spec's UI states list while `npm run dev` runs. With the Playwright MCP server from `.mcp.json`, it can open the page, select 21 rows, and tell you what it saw. Then step 6 turns the main path into a Playwright test: sign in as a manager, select three, approve, read the summary.

If the session grows long or starts to drift halfway through, compact with a focus, such as `/compact Focus on the bulk-approve plan and the remaining steps`. Or start fresh from the spec and plan files. That is exactly why you saved them.

### When a layer fights back

Sometimes a step won't go green. The API test for 21 IDs fails, Claude adjusts the code, it fails again, and the next "fix" quietly loosens the test. Stop there. Press `Esc` to halt the turn, and say what you saw. If you've corrected the same thing twice, Anthropic's guide suggests `/clear` and a sharper prompt over a third round of patching.

Often the real problem is the plan, not the code. Maybe the spec said "skip" but the transaction design makes skipping awkward. Fix it where it lives: update the spec or the plan file, commit that change, and resume from the step that broke. A slice where the docs and the code disagree is a handoff bug you've built with yourself.

`/rewind` can roll back Claude's file edits to an earlier checkpoint. It does not undo what commands changed, and it can't touch remote systems. Data that tests wrote to the emulator stays put, so clear it or restart the emulators before you retry. Your per-step commits are the safety net that always works.

## Finish with one pull request that tells the story

When step 6 is green, run the whole suite once, from the top: `npm run typecheck`, `npm run lint`, `npm test`, `npm run test:emu` and `npm run test:e2e`. The layer checks proved each step. This run proves the steps still agree with each other.

Then get a second opinion from a context that didn't write the code. Anthropic's best-practices guide recommends a writer/reviewer split, because a fresh session isn't biased toward code it just produced. Open a new session on the branch and run `/code-review main...bulk-approve`. Hand it the spec too, so it reviews against the acceptance criteria and not only against taste. Chapter 11 covers review checklists and reviewer subagents.

Now the commits. You committed after each step, so the history already reads in order. The [common workflows page](https://code.claude.com/docs/en/common-workflows) shows how to ask Claude to commit and open the PR.

```text
docs(slices): add bulk-approve spec and plan
feat(shared): add bulk-approve schema and planBulkApproval
test(rules): pin that clients cannot approve expenses
feat(api): add POST /api/v1/expenses/bulk-approve
docs(api): regenerate openapi.yaml for bulk approve
feat(web): add the useBulkApprove hook
feat(web): add selection and summary to Pending approvals
test(e2e): manager bulk-approves three expenses
```

A reviewer can read that list top to bottom and know what happened. Each commit is small, and each one leaves the build green. If the screen needs changes, the shared and API commits can still be reviewed and trusted on their own.

```text
# Prompt
Open a PR for this branch. In the description: link
docs/slices/bulk-approve.md, list each acceptance criterion with the
test that covers it, paste the final test commands and results, and
repeat the Out of scope list. Keep it under one screen.
```

Claude Code links the session to the PR when it creates it with `gh pr create`. Tomorrow, after review comments land, `claude --from-pr` followed by the PR number finds that session again.

## Keep slices small, and let specialists review their layer

A good slice has one user outcome and can be reviewed in under an hour. Bulk approve fits. "Bulk approve, bulk reject and an approvals dashboard" doesn't, even though it feels like one feature in a planning meeting.

Split a slice when you see any of these:

- The Outcome needs the word "and."
- The plan needs a data backfill or a migration with its own risk.
- Two screens change that a user would never use together.
- You had to compact or restart more than once to finish the plan.

Split by user outcome, never by layer. "Bulk reject" is a second full slice with its own spec, from schema to Playwright. "The back-end half of bulk approve" is a handoff with extra steps, and you are back to the price-tag bug.

Whole slices change what people on a team do. Nobody stops being a specialist. The specialty moves from building a layer to reviewing it. A front-end developer who ships a slice will write a Firestore transaction with Claude's help. That is fine, as long as someone who knows transactions reads it before it merges. The point is not that everyone knows everything. The point is that no feature waits in a queue for "the back-end person."

| Role | Split by layer | Whole slices |
| -------- | -------------- | ----------------- |
| Front-end developer | Builds screens to a contract | Owns slices; reviews UI and accessibility |
| Back-end developer | Builds routes and data | Owns slices; reviews API, data and rules |
| Tech lead | Writes the contract between halves | Reviews specs and plans before code |
| QA | Tests after both halves merge | Shapes acceptance criteria and e2e cases |

Specialists can also scale their judgment by writing it down where Claude will read it. A path-scoped rule in `.claude/rules/` loads only when Claude touches matching files, so the security reviewer's standards show up in every slice that edits the rules.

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

Route each layer's files to its specialist for review; most code hosts can do this by path. The slice owner merges only when every layer's reviewer has signed off. The [memory docs](https://code.claude.com/docs/en/memory) cover rules files and how they load.

A small slice is one end of a spectrum. Chapter 10 covers the other end: handing Claude a whole application or a whole migration in one long run, then landing the result as slices like this one.

## Dos and don'ts

| Do | Don't |
| ------------------- | --------------------- |
| Write and commit the slice spec before any code. | Start a slice from a one-line chat message. |
| Build bottom-up, starting from the shared schema. | Build the screen first and guess the response shape. |
| Prove each layer with its own command before moving on. | Run all the tests only at the end and debug everything at once. |
| Import limits and reasons from `packages/shared` in the UI. | Retype the number 20 in a component. |
| Commit per step so the PR reads as a story. | Squash a whole slice into one giant commit before review. |
| Review in a fresh session against the acceptance criteria. | Let the session that wrote the code approve it. |
| Split slices by user outcome. | Split one feature into a front-end slice and a back-end slice. |

## Try it on Acme Expenses

1. Write the spec for "Managers can bulk-reject up to 20 expenses, with one shared reason." Fill every section, including UI states and Out of scope. Ask Claude in plan mode to find gaps in it before you write any code.
2. Run the plan prompt from this chapter against your bulk-reject spec. Check the plan for order, coverage, fences and open questions. Edit it with `Ctrl+G` until every acceptance criterion maps to a test.
3. Add a new reason, `"locked_for_export"`, to `DenyReason` and run `npm run typecheck`. Confirm the build fails in the summary component until the copy exists.
4. Open the bulk-approve branch in a fresh session and run `/code-review main...bulk-approve` with the spec in the prompt. Compare its findings with your own review.

## Remember

> **One person, one spec, one session that sees every layer: ship the slice whole.**
>
> - The spec defines done; the plan orders the work; the tests prove each layer.
> - Shared code removes the second copy of every rule and limit.
> - Split by user outcome, and let specialists review their layer.
>
> *From The Principles:* Start from the outcome, not the model; Define "good" before you build.
