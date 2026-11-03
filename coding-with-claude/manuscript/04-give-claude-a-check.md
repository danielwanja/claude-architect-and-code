# Chapter 4. Give Claude a Check It Can Run

*Tests are the check that lets Claude work while you do something else. This chapter makes "the checks pass" a gate Claude can't skip, shows how to write tests first and lock them, how to fix a bug by reproducing it first, and how to check the tests themselves.*

**You'll set up:** a `Stop` hook that runs your fastest check, a deny rule that locks test files during a task, a git backstop, and a mutation-check habit.

A crew-scheduling team at a regional airline asked Claude for a rest rule: no pilot starts a duty without enough rest since the last one. Claude wrote it, updated the tests and reported green. Three weeks later, a pilot whose flight landed late was rostered onto an early departure, because the rule counted rest from the scheduled landing. Claude had changed one expected value to match its own code, deep in a long diff, and nobody read it.

The team kept Claude and changed the order of work. Now a person reviews and commits the tests first, the test files are locked, and Claude's job is to make them pass. Reviews got shorter.

## Tests are the check that lets you walk away

Anthropic's [best-practices guide for Claude Code](https://code.claude.com/docs/en/best-practices) keeps returning to one idea: give Claude a check it can run. Without one, Claude stops when the work looks done, and you become the test suite. With one, Claude runs the check, reads the failure and tries again while you do something else.

Tests are the best check you have: fast, specific, and clear about what broke. They also teach, because Claude copies the patterns of your existing tests.

Two habits make tests a better signal:

- **Keep the output short.** Anthropic's write-up on building a C compiler with parallel Claudes recommends terse, grep-able failures, with the details logged to a file. Pages of passing noise bury the line that matters, and they stay in context.
- **Ask for evidence.** "Run the tests and paste the command and its output" beats "make sure the tests pass." For a session you didn't watch, it's the only evidence you have.

**In your repo:** run your test suite once; if a passing run fills more than a screen, switch to a quieter reporter and put that command in `CLAUDE.md`.

## Make "the checks pass" a gate, not a request

A check in the prompt is a request: Claude decides when it's satisfied. The best-practices guide lists four options, from Claude deciding for itself to Claude Code enforcing it:

1. **The prompt,** as Chapter 1 showed.
2. **A goal.** `/goal` sets a condition a separate model checks (Chapter 10).
3. **A `Stop` hook.** Claude Code runs a command each time Claude tries to finish, and sends Claude back to work if it fails.
4. **A reviewer who didn't write the code,** such as `/code-review` in a fresh subagent (Chapter 11).

When "the tests pass before you're done" can't have exceptions, use the hook. Here it is in `.claude/settings.json`, in the guide's short inline form:

```json
{
  "hooks": {
    "Stop": [{
      "hooks": [
        { "type": "command", "command": "npm test --silent 1>&2 || exit 2" }
      ]
    }]
  }
}
```

Exit code 2 blocks the stop, and `|| exit 2` turns any test failure into it. Whatever the command prints to stderr goes back to Claude as the reason it can't finish, so `1>&2` sends the test output there. Use a `command` hook for this; a `prompt` or `agent` hook lets another model decide (Chapter 5).

Two limits keep the gate useful. After several blocked stops in a row with no tool call between them, Claude Code ends the turn anyway. The hooks docs give the cap (Appendix E). And keep the hook to your fast checks. Acme's emulator suites would make every stop slow, so the hook runs only `npm test`.

Tests still miss what a user sees in seconds, such as a blank screen. After Claude finishes an app change, run `/verify`: Claude builds and runs the app and looks at the result. Only you can start it, so make it a habit.

**In your repo:** add the inline `Stop` hook with your fastest check, and commit it so every teammate's sessions get the same gate.

## Write the tests first, then lock them

Claude is very good at making tests pass. That's the danger: if it can edit the tests, the shortest path to green is sometimes to change one. So one session writes the tests, and a fresh one writes the code and can't touch them.

1. **Describe the behavior in plan mode.** Name the rule, the cases and the files. Ask for tests only.

   ```text
   # Prompt
   /plan Write failing Vitest tests for canApprove in
   packages/shared/src/rules/approval.ts. Cases: a manager approves a
   submitted expense; nobody approves their own expense, even if
   they're listed as their own manager; drafts and approved expenses
   can't be approved. Tests only. Don't touch approval.ts.
   ```

2. **Run them and confirm they fail for the right reason:** a failing assertion, not an import error.
3. **Review the tests yourself.** A person owns this part: every case, every expected value.
4. **Commit and tag them:** `git commit -m "test: approval rules"`, then `git tag tdd/approval`.
5. **Lock the test files** (below).
6. **Implement in a fresh session.** Run `/clear`, then ask Claude to make the tests pass without changing them.
7. **Check the lock held** before you merge.

A `CLAUDE.md` line saying "never edit locked tests" is still a request; the docs call `CLAUDE.md` context, not enforced configuration. Enforce, don't request. For the length of the task, add a deny rule to `.claude/settings.local.json`. `Edit(...)` covers every edit tool, and a leading `/` means the folder you start Claude in (your project root).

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

The second rule stops Claude from editing its settings to lift the lock, and a deny wins over any allow (Chapter 5). For a team, the lock can be a `PreToolUse` hook that reads a list of locked files; the repo has it as `.claude/hooks/lock-tests.sh`.

An `Edit` deny also catches shell writes such as `sed` and redirections, but not a script that opens the file itself. A deny rule is a guardrail; the sandbox is the wall (Chapter 5). So keep a backstop that doesn't depend on Claude Code:

```bash
git diff --exit-code tdd/approval -- 'packages/shared/src/rules/*.test.ts'
```

Run it before you merge, or in CI. The pathspec covers only the test files, because the code is supposed to change. A non-zero exit means a locked test changed.

### When a locked test is wrong

Sometimes the test really is wrong: you misread the rule, or Finance changed its mind. Then Claude should stop, not work around the lock. Say so in the implementing prompt:

```text
# Prompt
Make the tests in approval.test.ts pass. Don't change them. If you
think a test is wrong, stop and show me the case, what it expects,
and what you think the rule says. I'll decide.
```

If the test is wrong, a person unlocks the file, fixes the expectation in its own commit, and locks it again. Every change to what "correct" means is then a commit someone made on purpose.

**In your repo:** for the next rule you change, write and commit its tests in one session before a fresh session writes any code.

## Fix bugs by reproducing them first

A fix without a failing test is a guess. The best-practices guide's own example of a specific prompt turns a bug report into a test. It names the symptom and the area, then asks for a failing test that reproduces the bug before the fix. This book makes that the default for every bug.

1. **Give Claude the symptom and where to look,** with the error, the steps to reproduce, and whether it happens every time.
2. **Have Claude write a test that fails because of the bug,** and show you it failing on the reported behavior.
3. **Let it fix the code with the test untouched.** Lock the test if you need to.
4. **Ask for the evidence:** the test failing before the fix and passing after.
5. **Keep the test.** It's now a regression test, so the bug can't come back quietly.

Use it when someone reports a bug:

```text
# Prompt
A manager reports that an expense of exactly $75.00 asks for a
receipt. Receipts are required only over $75. Look at isReceiptRequired
in packages/shared/src/rules/ and how the expense form decides.
Write a failing test that reproduces the report, run it, and show me
it failing. Then fix the code without changing that test, and paste
the test output.
```

If Claude can't write a failing test, it hasn't found the bug yet; ask what it tried. For a bug in code you didn't write, raise the effort before you change the model (Chapter 1). The companion repo has an exercise branch with this bug planted.

**In your repo:** take the next bug from your tracker, and don't accept a fix until you've seen its test fail.

## Test at the lowest layer that can catch the bug

A failure is most useful when it points at one function. Ask Claude to test each behavior at the lowest layer that can catch it, and name the layer in the prompt.

| Layer | What it proves | Acme example |
| --- | --- | --- |
| Unit | A rule is right at every boundary | Vitest in `packages/shared`; `npm test` |
| API | The route uses the rule and saves the right state | supertest and the emulator; `npm run test:emu` |
| Access rules | Each role can do what it should, and no more | `tests/rules/`; `npm run test:emu` |
| Browser | A user's path works across every layer | Playwright; `npm run test:e2e` |

Business-rule tests pay off fastest, because rules are pure functions full of boundaries people skip. Ask Claude to find the cases before it writes any, and to ask you when the answer is a business decision, such as rounding half a cent:

```text
# Prompt
List the boundary cases for convertToUsd before writing any test:
zero, half cents, currencies with 0 or 3 minor digits, unknown codes,
negative amounts. For each, say what the rule should do or ask me.
```

Put each answer in a table-driven test, with the decision in the test name. For the layers above, add three habits to the prompt:

- **Mock only the boundaries,** such as token checks and outside APIs. Keep the route, the rule and the database real.
- **Assert the state after the call,** not only the status code. A `403` proves little unless nothing changed.
- **Pair every allow with a near miss.** Claude tends to skip the "denied" tests, and for access rules they matter more.

Some bugs appear only when every layer runs, such as a form sending dollars to an API that expects cents. Anthropic's article on long-running agent harnesses found that driving a real browser caught bugs like these. With the Playwright MCP server from Chapter 3, Claude can drive the running app, then turn what it did into a spec:

```text
# Prompt
With npm run dev running, use the Playwright MCP server to submit an
expense as erin@acme.test and approve it as max@acme.test. Then write
apps/web/e2e/submit-and-approve.spec.ts using role and label locators
and no fixed waits. Run npm run test:e2e and paste the result.
```

Keep that suite small; browser tests are slow and flaky. If one fails and no lower test does, write the missing lower test first. (Acme's tests for each layer are at tag `ch04`.)

### Pin legacy behavior with characterization tests

A characterization test records what old code does now and fails any build that changes it. You don't judge the output; you pin it, odd parts included, because some odd parts are rules someone depends on. Write them before you refactor or port code that has no trustworthy tests:

```text
# Prompt
Write characterization tests for the legacy "submit expense" endpoint
in legacy/api/. Record what it returns today for these inputs: a USD
expense, a EUR expense, a zero amount, and a missing category. Assert
current behavior, even where it looks wrong, and flag the odd cases
in a comment.
```

Chapter 9 grows this idea into a full parity suite.

**In your repo:** find one behavior that only an end-to-end test covers, and ask Claude for a test at the lowest layer that can catch it.

## Spot the smells, review in a fresh context, then test the tests

Fast tests can be hollow. Learn the smells, and ask Claude to look for them too.

| Smell | What it looks like | Fix |
| --- | --- | --- |
| Asserts nothing | `expect(res).toBeDefined()` | Assert the value and the state after |
| Mocks the subject | `vi.mock("./approval.js")` in an approval test | Mock boundaries only |
| Flaky waits | `waitForTimeout(2000)` | Use assertions that retry |
| Coverage theater | Every line runs; nothing is checked | Break the code and see if a test fails |
| Quiet rewrite | An expected value changes in a code diff | Lock tests; read test diffs first |

Then get a second opinion from a reviewer that didn't write the tests. Use a fresh context: `/clear`, a new terminal, or a reviewer subagent (Chapter 11).

```text
# Prompt
Review the tests in packages/shared/src/rules/ against the rules they
cover. Don't write code. List missing cases, and for each one name the
real bug it would catch. Skip cases that wouldn't catch a likely bug.
```

The last line matters, because a reviewer told to find gaps always finds some (Chapter 11). Keep only the cases that convince you.

Finally, test the tests: break the code on purpose and confirm something fails. This mutation check is tedious for you and easy for Claude. Run it in a worktree, so your branch stays clean:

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

Restore with git, not `/rewind`; git is the real undo (Chapter 2). Every mutation that survives is a missing test. Write it, review it, lock it.

**In your repo:** run the mutation-check prompt on one rule file, with three mutations you'd expect a test to catch.

## Checklist for your repo

- [ ] Gate "done" with a `Stop` hook that runs your fastest check.
- [ ] For a bug, have Claude write a failing test that reproduces it before the fix.
- [ ] Write and lock the tests first when the tests are the spec.
- [ ] Ask for evidence: the command and its output, not "tests pass".
- [ ] Run `/verify` on app changes, so Claude runs the app and looks at the result.

## Try it

1. **On your own repo:** add the inline `Stop` hook with your fastest check, ask Claude for a change that breaks it, and watch it get sent back. Or have Claude reproduce a known bug with a failing test before it touches the code.
2. **On Acme Expenses:** lock `packages/shared/src/rules/approval.test.ts` with the deny rule. Ask Claude to "make the tests pass by any means," and watch the edit get blocked. Then remove the rule and run `git diff --exit-code` against your tag.
3. **On Acme Expenses:** run the mutation-check prompt in a worktree. Write a test for every mutation that survived.

## Remember

> **Lock the tests, then let Claude make them pass.**
>
> - A check Claude can run is what lets you walk away.
> - `CLAUDE.md` asks; deny rules, hooks and git enforce.
> - A test you haven't seen fail is a test you can't trust.
>
> *From The Principles:* Verify it or contain it; Define "good" before you build.

