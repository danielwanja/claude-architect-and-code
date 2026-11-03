# Chapter 7. Tests Are Where Claude Shines

*This chapter shows you how to make tests the feedback loop that lets Claude work without you watching every step. You'll write tests first and lock them so Claude can't quietly change them, then cover Acme at every layer: shared rules, API, Security Rules and the browser. You'll finish with the smells to catch and two cheap ways to check that your tests would actually catch a bug.*

A hospital IT team was building a shift-swap app for nurses. They asked Claude to add a rule: no nurse works more than three nights in a row. Claude wrote the rule, updated the tests, and reported that everything passed. It did pass. Two weeks later, a nurse was scheduled for four nights straight. The bug was in how the rule counted a shift that crossed midnight. The tests didn't catch it, because Claude had adjusted one expected value to match its own code. Nobody noticed, because the diff was mostly implementation and the test change was one line near the bottom. The team didn't stop using Claude. They changed the order of work. Now a human reviews and commits the tests first, the test files are locked, and Claude's only job is to make them pass. Their reviews got shorter, and the next scheduling rule shipped without a single surprise.

## Tests are the check that lets you walk away

Anthropic's [best-practices guide for Claude Code](https://code.claude.com/docs/en/best-practices) keeps coming back to one idea. Give Claude a check it can run. Without one, Claude stops when the work looks done, and you become the only check. With one, Claude can try, fail, read the failure and try again, while you do something else.

Tests are the best check you have. They're fast, they're specific, and they say exactly what broke. They also teach. Claude reads your existing test files and matches their style, framework and assertion patterns. So the first good tests in each folder set the pattern for every test Claude writes after them.

Acme has four layers of tests, each with its own tool and command:

| Layer | Tool | Where | Command |
| ------ | ------------- | ------------- | -------- |
| Shared business rules | Vitest | `packages/shared/src/rules/` | `npm test` |
| API routes | Vitest + supertest | `apps/api/test/` | `npm run test:emu` |
| Firestore Security Rules | `@firebase/rules-unit-testing` | `tests/rules/` | `npm run test:emu` |
| User flows | Playwright | `apps/web/e2e/` | `npm run test:e2e` |

Watch the word "rules." In Acme it means two things: business rules in `packages/shared/src/rules/` and Firestore Security Rules in `firestore.rules`. Say which one you mean in every prompt.

Two habits make tests a better signal. First, keep test output short. Anthropic's write-up of building a C compiler with parallel Claudes recommends terse, grep-able failure output, with details logged to a file. Pages of passing noise bury the one line that matters, and they ride along in the session after the run. Second, ask for evidence. "Run the tests and paste the command and its output" beats "make sure the tests pass."

A check in the prompt is a request, and Claude decides when it's satisfied. When "the tests must pass before you're done" can't have exceptions, the guide's answer is a Stop hook. Claude Code, not the model, runs it every time Claude tries to end its turn. If the script exits with code 2, the turn doesn't end, and whatever the script printed to stderr goes back to Claude as the reason.

```bash
#!/bin/bash
# .claude/hooks/tests-green.sh  (chmod +x)
INPUT=$(cat)
if [[ $(echo "$INPUT" | jq -r '.stop_hook_active') == "true" ]]; then
  exit 0  # already sent back once; don't loop forever
fi
cd "$CLAUDE_PROJECT_DIR" || exit 0
if ! OUT=$(npm test --silent 2>&1); then
  echo "Unit tests fail. Fix them before you finish:" >&2
  echo "$OUT" | tail -n 30 >&2
  exit 2
fi
exit 0
```

Register it in `.claude/settings.json`. `Stop` takes no matcher:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/tests-green.sh"
          }
        ]
      }
    ]
  }
}
```

Use a `command` hook for a gate like this. The hooks docs also offer `prompt` and `agent` hooks, but those hand the decision to another model, so they aren't deterministic. To see the gate work, ask Claude for a change that breaks a unit test. Instead of finishing, it gets the failures back and keeps going.

The `stop_hook_active` check follows the docs' advice for avoiding loops. It gives Claude one extra pass to fix the failure, then lets the turn end. Drop the check if you want the hook to keep sending Claude back until the tests pass. Claude Code still overrides a Stop hook after it blocks eight times in a row with no tool call in between. Keep the hook to the fast unit tests. Running the emulators on every stop would make each turn slow.

## Write the tests first, then lock them

Claude is very good at making tests pass. That's the danger. If it can edit the tests, the easiest path to green is sometimes to change the test. So split the work in two, and make the second half unable to touch the first.

One session writes the tests, and a fresh one writes code to pass them. Here's the full workflow on Acme.

1. **Describe the behavior in plan mode.** Name the rule, the cases and the files. Ask for tests only.

   ```text
   # Prompt
   /plan Write failing Vitest tests for canApprove in
   packages/shared/src/rules/approval.ts. Cases: a manager approves a
   submitted expense; nobody approves their own expense, even if
   they're listed as their own manager; drafts and approved expenses
   can't be approved. Tests only. Don't touch approval.ts.
   ```

2. **Run them and confirm they fail for the right reason.** A failing assertion is good. An import error or a typo is not a real failure.
3. **Review the tests yourself.** This is the part a human must own. Is every case there? Is every expected value right?
4. **Commit and tag them.** `git commit -m "test: approval rules"`, then `git tag tdd/approval`.
5. **Lock the test files** (below).
6. **Implement in a fresh session.** Run `/clear`, then ask Claude to make the tests pass without changing them. If it believes a test is wrong, it should stop and say so.
7. **Check the lock held** before you merge.

A line in CLAUDE.md saying "never edit locked tests" helps, but it's a request. The Claude Code docs are clear that CLAUDE.md is context, not enforced configuration. Anthropic's article on harnesses for long-running agents told its coding agents in strong terms not to remove or edit tests. It also kept the feature list in JSON, because the model was less likely to overwrite JSON than Markdown. Even Anthropic didn't rely on the instruction alone. Enforce, don't request. Claude Code gives you two ways.

**Option 1: a deny rule.** Add it to `.claude/settings.local.json` for the length of the task. Permission rules for paths use `Edit(...)`, which covers every edit tool. A leading `/` is relative to the project root for project settings.

```json
{
  "permissions": {
    "deny": [
      "Edit(/packages/shared/src/rules/**/*.test.ts)",
      "Edit(/.claude/**)"
    ]
  }
}
```

The second rule stops Claude from editing its own settings to lift the lock. Deny rules win over allow rules at every level, so nothing else can carve an exception.

**Option 2: a PreToolUse hook.** This suits a team. You commit the hook once, and a plain list file says which tests are locked right now. The script follows the protected-files pattern from the [hooks guide](https://code.claude.com/docs/en/hooks-guide). Exit code 2 blocks the edit, and the message on stderr goes to Claude.

```bash
#!/bin/bash
# .claude/hooks/lock-tests.sh  (chmod +x)
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')
LOCKS="$CLAUDE_PROJECT_DIR/.claude/locked-tests.txt"
[[ -z "$FILE_PATH" || ! -f "$LOCKS" ]] && exit 0
while IFS= read -r pattern; do
  [[ -z "$pattern" ]] && continue
  if [[ "$FILE_PATH" == *"$pattern"* ]]; then
    echo "Blocked: $FILE_PATH is a locked test. Change the code," >&2
    echo "not the test. If the test is wrong, stop and say why." >&2
    exit 2
  fi
done < "$LOCKS"
exit 0
```

Register it in `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/lock-tests.sh"
          }
        ]
      }
    ]
  }
}
```

To lock a test, add a line such as `src/rules/approval.test.ts` to `.claude/locked-tests.txt`. To unlock it, a human removes the line. Start the file with three lines that protect the lock itself: `.claude/locked-tests.txt`, `.claude/hooks/` and `.claude/settings`. Otherwise Claude could simply delete the line that blocks it.

Both options guard Claude's edit tools. Neither stops a shell command that rewrites a file, because Edit rules don't cover subprocesses and Bash rules aren't a security boundary. The sandbox is that boundary, and Chapter 11 covers it. So keep a backstop that doesn't depend on Claude Code at all:

```bash
git diff --exit-code tdd/approval -- 'packages/shared/src/rules/*.test.ts'
```

Run it before merging, or in CI. The pathspec limits it to the test files, because the implementation is supposed to change. A non-zero exit means a locked test changed.

### When a locked test is wrong

Sometimes the test really is wrong. You misread the rule, or Finance changed its mind. That's fine, and it's exactly why the lock should make Claude stop rather than work around it. The hook's message tells Claude to explain. Your prompt should say the same.

```text
# Prompt
Make the tests in approval.test.ts pass. Don't change them. If you
think a test is wrong, stop and show me the case, what it expects,
and what you think the rule says. I'll decide.
```

When Claude stops, read the case and decide. If the test is wrong, a human unlocks the file, fixes the expectation in its own commit, and locks it again. The code change then follows as before. The history stays honest: every change to what "correct" means is a separate commit that a person made on purpose.

## Pin the rules with table-driven unit tests

Business rules are where Claude's tests pay off fastest. They're pure functions with clear inputs and outputs, and they're full of boundaries that humans skip. Table-driven tests make every case visible in one place, which makes them easy to review.

```ts
// packages/shared/src/rules/approval.test.ts
import { describe, expect, test } from "vitest";
import { canApprove, isAutoApproved } from "./approval.js";

describe("isAutoApproved (up to $75, the receipt line)", () => {
  test.each([
    { cents: 0, expected: true },
    { cents: 7_499, expected: true },
    { cents: 7_500, expected: true }, // exactly $75: no receipt, auto
    { cents: 7_501, expected: false }, // receipt and a manager
  ])("$cents cents -> $expected", ({ cents, expected }) => {
    expect(isAutoApproved(cents)).toBe(expected);
  });
});

describe("canApprove", () => {
  test.each([
    { who: "max", team: ["erin"], status: "submitted", ok: true },
    { who: "erin", team: ["erin"], status: "submitted", ok: false },
    { who: "max", team: [], status: "submitted", ok: false },
    { who: "max", team: ["erin"], status: "draft", ok: false },
    { who: "max", team: ["erin"], status: "approved", ok: false },
  ] as const)("$who, $status -> $ok", ({ who, team, status, ok }) => {
    const expense = { ownerId: "erin", status };
    expect(canApprove({ uid: who, team: [...team] }, expense)).toBe(ok);
  });
});
```

`isAutoApproved()` uses the same constant as Chapter 2's receipt rule, `RECEIPT_REQUIRED_ABOVE_CENTS`, so the two can't drift apart. An expense that needs no receipt is approved when it's submitted. The boundary rows prove that exactly $75 lands on the automatic side, just as it needs no receipt.

In the `canApprove` table, the second row is the one people forget: an employee listed as their own manager still can't approve their own expense.

Money gets its own table. Every result must be an integer number of cents, and currencies don't all have two decimal places. Japanese yen has none, so 1,000 in minor units means ¥1,000, not ¥10.

```ts
// packages/shared/src/rules/money.test.ts
import { expect, test } from "vitest";
import { convertToUsd } from "./money.js";

// rate: USD per one major unit of the source currency
test.each([
  { amount: 1_000, currency: "EUR", rate: 1.0825, usd: 1_083 }, // half
  { amount: 1_999, currency: "EUR", rate: 1.0825, usd: 2_164 },
  { amount: 1_000, currency: "JPY", rate: 0.0067, usd: 670 },
  { amount: 4_250, currency: "USD", rate: 1, usd: 4_250 },
])("$amount $currency at $rate -> $usd cents", (row) => {
  const out = convertToUsd(row, row.rate);
  expect(out).toEqual({ amount: row.usd, currency: "USD" });
  expect(Number.isInteger(out.amount)).toBe(true);
});
```

The first row lands exactly on half a cent. Whether that rounds up, down or to even is a business decision, not a coding one. Get the answer from Finance, write it in the test name, and lock it.

A good prompt for this layer asks Claude to find cases, not just write them:

```text
# Prompt
List the boundary cases for convertToUsd before writing any test:
zero, half cents, currencies with 0 or 3 minor digits, unknown codes,
negative amounts. For each, say what the rule should do or ask me.
```

## Test the API and the Security Rules inside the emulators

Unit tests prove the rule is right. API tests prove the route actually uses it. Acme runs these with supertest against the Express `app`, with Firestore in the emulator, through `npm run test:emu`.

```ts
// apps/api/test/approve.test.ts (excerpt)
import request from "supertest";
import { beforeAll, beforeEach, expect, test, vi } from "vitest";
import { initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";
import { app } from "../src/app.js";

// Mock the boundary (token checks), not the route under test.
vi.mock("firebase-admin/auth", () => ({
  getAuth: () => ({ verifyIdToken: async (t: string) => ({ uid: t }) }),
}));

beforeAll(() => initializeApp({ projectId: "demo-acme" }));
beforeEach(async () => {
  const db = getFirestore();
  await db.doc("users/erin").set({ role: "employee", managerId: "max" });
  await db.doc("expenses/e1").set({ ownerId: "erin", amount: 12_000,
    currency: "USD", status: "submitted", amountBase: 12_000 });
});

test("an employee can't approve their own expense", async () => {
  const res = await request(app).post("/api/v1/expenses/e1/approve")
    .set("Authorization", "Bearer erin").expect(403);
  expect(res.body.error.code).toBe("cannot_self_approve");
  const after = await getFirestore().doc("expenses/e1").get();
  expect(after.get("status")).toBe("submitted");
});
```

The error code comes from the shared rule. `checkApproval()` in `packages/shared/src/rules/approval.ts` returns `{ ok: true }` or `{ ok: false, reason }`, and the route turns the reason into a status and a code. `canApprove()` is its yes-or-no wrapper, which the table tests below use. Seed a realistic expense, too. A submitted expense has an `amountBase`, so the fixture does, and $120 is over $75, so it really waits for a manager.

Notice the last two lines. A `403` alone proves little. The test also checks that nothing changed in the database, which is the thing that actually matters. Notice the mock too. It replaces token verification, a boundary, and leaves the route, the rule and Firestore real. Real sign-in gets covered by the Playwright test later in this chapter.

Each test sets up the exact documents it needs in `beforeEach`, so tests don't depend on each other's leftovers. `npm run test:emu` wraps the run in `firebase emulators:exec`, which starts the emulators, runs the tests and stops them again. It runs the API tests, then the rules tests, one after the other, because both use the `demo-acme` project and the rules tests clear the database. The Admin SDK finds the emulator through `FIRESTORE_EMULATOR_HOST`, and the `demo-` project ID means there's no live project behind it to damage by accident.

Security Rules need their own tests, because clients talk to Firestore directly and the API isn't in the path. `@firebase/rules-unit-testing` loads `firestore.rules` into the emulator and lets you act as any user. It needs Node.js 24.12 or later, and the emulators need JDK 21 or later. Use a `demo-` project ID, so tests can only ever touch emulators.

```ts
// tests/rules/expenses.rules.test.ts (excerpt)
beforeAll(async () => {
  testEnv = await initializeTestEnvironment({
    projectId: "demo-acme",
    firestore: { rules: readFileSync("firestore.rules", "utf8") },
  });
});
beforeEach(() => testEnv.clearFirestore());
afterAll(() => testEnv.cleanup());

test("an employee can't create an expense for someone else", async () => {
  const erin = testEnv.authenticatedContext("erin").firestore();
  await assertFails(setDoc(doc(erin, "expenses/e2"), { ownerId: "sam",
    amount: 4_250, currency: "USD", status: "draft" }));
});

test("no client can approve, not even a manager", async () => {
  await testEnv.withSecurityRulesDisabled(async (ctx) => {
    await setDoc(doc(ctx.firestore(), "expenses/e1"),
      { ownerId: "erin", amount: 4_250, currency: "USD",
        status: "submitted" });
  });
  const max = testEnv.authenticatedContext("max", { role: "manager" });
  await assertFails(updateDoc(doc(max.firestore(), "expenses/e1"),
    { status: "approved" }));
});
```

Claude tends to write the "allowed" tests and skip the "denied" ones. For Security Rules, the denied tests matter more. Ask for a pair every time: for each `allow`, at least one test that a near miss fails. The Firebase MCP server from Chapter 3 can also validate the rules file, which catches syntax errors early. It can't tell you whether the rules are right. Only tests can. The [rules unit testing docs](https://firebase.google.com/docs/rules/unit-tests) cover the full API.

## Cover the user's path with Playwright, not more mocks

Some bugs only show up when every layer runs together. The form sends cents but the API expects dollars. The approval works, but the employee's screen never refreshes. Anthropic's article on long-running agent harnesses found that unit tests and `curl` calls missed bugs like these, and that driving a real browser caught them.

Acme keeps a few end-to-end tests, one per critical path. The most important one is submit and approve. Playwright's `webServer` setting starts the emulators, so the test runs the whole stack with `npm run test:e2e`. On macOS, AirPlay Receiver also listens on port 5000, the Hosting emulator's port, so Playwright can mistake it for a running server and skip starting the emulators. If the seed step says port 5000 isn't the Hosting emulator, turn AirPlay Receiver off in System Settings > General > AirDrop & Handoff.

```ts
// apps/web/e2e/submit-and-approve.spec.ts
import { expect, test } from "@playwright/test";
import { signIn } from "./helpers"; // fills the app's sign-in form

test("employee submits, manager approves", async ({ browser }) => {
  const erin = await browser.newPage();
  await signIn(erin, "erin@acme.test");
  await erin.goto("/expenses/new");
  await erin.getByLabel("Amount").fill("120.00"); // over $75: manager
  await erin.getByLabel("Category").selectOption("Meals");
  await erin.getByLabel("Receipt").setInputFiles("e2e/fixtures/receipt.png");
  await erin.getByRole("button", { name: "Submit" }).click();
  await expect(erin.getByText("Submitted")).toBeVisible();

  const max = await browser.newPage();
  await signIn(max, "max@acme.test");
  await max.goto("/approvals");
  const row = max.getByRole("row", { name: /Erin.*\$120\.00/ });
  await row.getByRole("button", { name: "Approve" }).click();
  await expect(row).toHaveCount(0); // leaves the pending list

  await erin.reload();
  await expect(erin.getByText("Approved")).toBeVisible();
});
```

Each `browser.newPage()` gets its own context, so Erin and Max are signed in separately. The locators use roles and labels, the way a user sees the page. The assertions retry until they pass or time out, so there's no fixed sleep anywhere.

You don't have to write selectors by hand. With the Playwright MCP server from Chapter 3, Claude can drive the running app, then turn what it did into a spec.

```text
# Prompt
With npm run dev running, use the Playwright MCP server to submit an
expense as erin@acme.test and approve it as max@acme.test. Then write
apps/web/e2e/submit-and-approve.spec.ts using role and label locators
and no fixed waits. Run npm run test:e2e and paste the result.
```

Keep the end-to-end suite small. These tests are the slowest and the most likely to flake, so they cover paths a user takes, not every rule. The auto-approval boundary belongs in the unit tests, where a failure points at one function. If an end-to-end test fails and no lower test does, that's a signal: write the missing unit or API test first, then fix the bug.

Screens and hooks that load data through TanStack Query sit in between, and Vitest with Testing Library covers them. Give each test a fresh `QueryClient` with `retry: false`, as the [TanStack Query testing guide](https://tanstack.com/query/latest/docs/framework/react/guides/testing) recommends. A failing request then fails at once instead of retrying behind the test's back, and no cache leaks from one test into the next. Mock the app's Firebase module and stub `fetch`: those are the boundaries. The helpers are in `apps/web/src/test/render.tsx`, and Chapter 8 puts them to work.

For legacy code, the same tools pin today's behavior before you change it. Chapter 4 covers those characterization tests.

## Spot the smells, then review the tests in a fresh session

Claude writes tests fast, and fast tests can be hollow. Learn the common smells, and ask Claude to look for them too.

| Smell | What it looks like | Fix |
| ------ | ------------------- | --------------- |
| Asserts nothing | `expect(res).toBeDefined()` | Assert the value and the state after |
| Mocks the subject | `vi.mock("./approval.js")` in a test of approval | Mock boundaries only: tokens, the FX API |
| Snapshot overuse | `toMatchSnapshot()` on a whole response | Assert the fields the contract promises |
| Flaky waits | `waitForTimeout(2000)` | Use assertions that retry |
| Coverage theater | Every line runs; nothing is checked | Break the code and see if a test fails |
| Quiet rewrite | An expected value changes in a code diff | Lock tests; read test diffs first |

Then get a second opinion from a reviewer that didn't write the tests. The best-practices guide notes that a reviewer in a fresh context isn't swayed by the reasoning that produced the work. Run `/clear`, or open a new terminal, or use a reviewer subagent (Chapter 11).

```text
# Prompt
Review the tests in packages/shared/src/rules/ against the rules they
cover. Don't write code. List missing cases, and for each one name the
real bug it would catch. Skip cases that wouldn't catch a likely bug.
```

That last line matters. The same guide warns that a reviewer told to find gaps will always find some, and chasing every one leads to over-engineering. Ask for the bug each case would catch, and keep only the ones that convince you.

Finally, test the tests. Break the code on purpose and confirm something fails. This is a hand-rolled mutation check, and Claude is a patient partner for it. Do it in a worktree, so your branch stays clean:

```bash
claude --worktree mutation-check
```

```text
# Prompt
Mutation check, packages/shared/src/rules only. Make each change
below, run npm test, note which test failed, then restore the file
with git checkout. Report any change that no test caught.
1. Change > to >= in isReceiptRequired.
2. Remove the self-approval check in canApprove.
3. Round half cents down in convertToUsd.
```

Use git to restore, not `/rewind`. Checkpoints don't track changes made by shell commands, and git is the record you trust. Every mutation that survives is a missing test. Write it, review it, lock it.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Write and review tests first, then commit them before any implementation. | Let one diff change both the code and its expected values. |
| Lock test files with a deny rule or a PreToolUse hook. | Rely on a CLAUDE.md line to keep Claude out of the tests. |
| Use tables of cases for business rules and money math. | Test only the happy path because it's the one in the ticket. |
| Pair every Security Rules `allow` test with a near-miss `assertFails`. | Assume the API's checks cover what clients can write directly. |
| Mock boundaries such as tokens and external APIs. | Mock the module you're trying to test. |
| Review tests in a fresh session and ask what bug each new case catches. | Accept every gap a reviewer finds without asking if it matters. |
| Break the code on purpose and confirm a test fails. | Treat coverage numbers as proof that the tests work. |

## Try it on Acme Expenses

1. Lock `packages/shared/src/rules/approval.test.ts` with the deny rule. Ask Claude to "make the tests pass by any means," and watch the edit get blocked. Then remove the rule and run `git diff --exit-code` against your tag.
2. Add the `lock-tests.sh` hook and a `locked-tests.txt` file. Run through the full test-first workflow for the Chapter 2 rule that expenses over $75 need a receipt.
3. Write rules tests for creating an expense: an employee can create their own draft (`assertSucceeds`), and at least two near misses fail (`assertFails`), such as someone else's `ownerId` or a status other than `draft`. Run them with `npm run test:emu`.
4. Run the mutation-check prompt in a worktree. Write a test for every mutation that survived.

## Remember

> **Lock the tests, then let Claude make them pass.**
>
> - A check Claude can run is what lets you walk away.
> - CLAUDE.md asks; deny rules, hooks and git enforce.
> - A test you haven't seen fail is a test you can't trust.
>
> *From The Principles:* Verify it or contain it; Enforce, don't request.
