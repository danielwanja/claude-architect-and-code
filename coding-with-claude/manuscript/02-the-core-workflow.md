# Chapter 2. Explore, Plan, Code, Verify, Commit

*This chapter gives you the workflow you'll use for almost every real change. You'll explore, plan, build in small checked steps, and commit, using one Acme feature from first question to pull request. You'll also learn how to steer when a session goes sideways.*

A developer at a logistics startup got a ticket: deliveries over a certain value need a signature on drop-off. It sounded small. She asked Claude Code to add it, and a few minutes later the driver app showed a signature pad for high-value parcels. The tests passed. She merged it.

A week later, support found parcels marked delivered with no signature. The partner integration posted deliveries straight to the API, and the API had never heard of the rule. Claude had done exactly what it was asked. Nobody had asked it where the rule needed to live.

On the next ticket she tried a different order. First she asked Claude to explain how a delivery became "delivered," on every path. Then she asked for a plan and read it. The plan named the API, the driver app and the partner endpoint, and it asked one question she hadn't thought of. The code took about as long as before. The rework took none.

## Run the five steps in order when the change matters

Anthropic's best-practices guide for Claude Code doesn't prescribe a fixed sequence. It asks for three things: tell Claude what it can't see, give it a check to run, and enforce the rules that can't have exceptions. This book's workflow is one way to do all three on a change that matters. It has five steps, and "verify" is one of them, because a step without a check isn't finished:

1. **Explore.** Claude reads the code that the change touches and explains it. Nothing changes.
2. **Plan.** Claude writes a plan, in plan mode or from a short written brief. You read it, edit it and approve it.
3. **Code.** Claude builds the plan one step at a time.
4. **Verify.** After each step, Claude runs the checks and shows the output.
5. **Commit.** Claude writes the commits and opens a pull request. You read both.

The running feature for this chapter is a new Acme rule: **an expense over $75 needs a receipt image before it can be submitted.** Drafts can still be saved without one. It touches the shared rules, the API and the web form, so it's small enough to finish in a sitting and big enough to go wrong.

Start the session in plan mode, so nothing can change while you look around:

```bash
claude --permission-mode plan
```

Then explore. Name the places you already know about, and ask for the ones you don't:

```text
# Prompt
Read packages/shared/src/rules, apps/api/src/routes/expenses.ts,
and the expense form in apps/web/src. Don't change anything.
Explain how submission works today: where the amount is converted
to USD, where validation happens, and which tests cover each part.
Is there any other path that can submit an expense?
```

Read the answer like a code review. Did Claude find where the conversion to USD happens? Did it notice that the partner API and the web app might take different paths? Ask follow-ups until you could explain the flow to a teammate. Exploration is cheap. Fixing a wrong assumption after the code exists is not.

## Plan in plan mode, and edit the plan before you approve it

Plan mode lets Claude read files and run read-only commands, but it doesn't edit your source files. The docs describe it under "Plan before editing" on the [common workflows page](https://code.claude.com/docs/en/common-workflows). There are three ways in. Press `Shift+Tab` until the status bar shows plan mode. Start with `claude --permission-mode plan`, as you just did. Or prefix a single prompt with `/plan`, as in `/plan add the receipt rule`.

Plan mode is one good way to plan, not the only one. A tight written brief or a spec file that Claude builds from works too, and for a long run it often works better, because it outlasts the conversation. This chapter uses plan mode; Chapter 10 shows when to reach for a brief instead.

Ask for a plan that's specific enough to review:

```text
# Prompt
Plan this change: an expense whose USD amount is over $75 can't
be submitted without a receipt image. Drafts can still be saved
without one. Put the rule in packages/shared/src/rules and use it
from the API and the web form. List the files you'll change, the
tests you'll add, and the commands you'll run to verify. Ask me
about anything unclear.
```

A good plan answers five questions. What changes, file by file? Where does the rule live, and who calls it? Which tests prove it, including the edge cases? Which commands verify each step? What is out of scope? Here's an excerpt of the kind of plan you want to see:

```text
1. packages/shared/src/rules/receipt.ts: isReceiptRequired().
   Unit tests at the boundary: 7,499, 7,500 and 7,501 cents.
2. apps/api/src/routes/expenses.ts: on submit, after conversion
   to USD, reject with a validation error if a receipt is required
   and missing. supertest cases in apps/api/test/.
3. apps/web/src: show the API's error on submit. Show a hint for
   USD expenses over $75. Saving a draft is never blocked.
4. Update openapi.yaml for the new error and its contract test.
Verify each step: npm run typecheck, npm test, npm run test:emu.
Question: is "over $75" strictly greater than 7,500 cents?
Out of scope: expenses already submitted.
```

Notice what makes it good. The rule lives in one place and two layers call it. The UI explains the rule, and the server enforces it. The boundary cases are named. The plan also asks a real question instead of guessing.

When the plan is ready, Claude Code offers three choices: **Yes, and use auto mode**, **Yes, manually approve edits**, or **No, keep planning**. Before you choose, press `Ctrl+G` to open the plan in your editor. Fix anything you disagree with, answer the open questions, and cut anything out of scope. Then approve. If you want to leave plan mode without approving, press `Shift+Tab`.

### Let Claude interview you when the ask is fuzzy

Sometimes you can't write a good planning prompt, because you don't know the answers yet. Product said "receipts for big expenses," and that's all you have. Anthropic's best-practices guide suggests turning the tables. Ask Claude to interview you until it could write the spec, then have it write `SPEC.md`. It asks about the parts you haven't pinned down, often as multiple-choice questions, until the answers add up.

```text
# Prompt
I want to require receipts on large expenses. Interview me about
it before you plan anything. Ask about thresholds, currencies,
drafts, existing expenses and error messages. Then write the
answers to SPEC.md.
```

When the spec is written, start a fresh session with `/clear` and build from `SPEC.md`. The new session gets a clean context and a written definition of done, not the whole back-and-forth. Keep the file: it's also what a reviewer checks the finished work against. Chapter 8 turns this idea into a full slice spec.

### Skip the plan when the diff fits in a sentence

Planning has a cost, and small changes don't need it. Use a simple test: if you could describe the diff in one sentence, skip the plan. "Rename the Submit button to Send for approval" doesn't need plan mode. "Fix the typo in the rejection email" doesn't either. Just ask, then check the diff.

The receipt rule fails that test. It touches three layers and has a boundary case, so it gets a plan.

## Build in small steps, and check each one

Approving the plan doesn't mean "go build all of it." Ask for one step at a time, with a check at the end of each. Small steps keep diffs small enough to read. They also keep mistakes local, so a wrong turn costs one step instead of the whole feature.

```text
# Prompt
Do step 1 of the plan only: the shared rule and its unit tests.
Run npm test and npm run typecheck and paste the output.
Then stop and wait for me.
```

The rule itself should be boring. Money is integer cents, and the comparison uses the converted USD amount:

```ts
// packages/shared/src/rules/receipt.ts

/** Expenses over $75 in company currency need a receipt. */
export const RECEIPT_REQUIRED_ABOVE_CENTS = 7_500;

export function isReceiptRequired(amountBase: number): boolean {
  return amountBase > RECEIPT_REQUIRED_ABOVE_CENTS;
}
```

Keep the number in that one constant. Later, the same $75 line drives auto-approval: an expense that needs no receipt is approved when it's submitted (Chapter 7 tests it). One constant in `packages/shared/src/rules` means the two rules can't drift apart.

The tests pin the boundary you agreed on in the plan:

```ts
// packages/shared/src/rules/receipt.test.ts
import { describe, expect, test } from "vitest";
import { isReceiptRequired } from "./receipt";

describe("isReceiptRequired", () => {
  test.each([
    [7_499, false],
    [7_500, false], // exactly $75: no receipt needed
    [7_501, true],
    [250_000, true],
  ])("amountBase %i -> %s", (cents, expected) => {
    expect(isReceiptRequired(cents)).toBe(expected);
  });
});
```

Read the diff with `git diff` before you move on. Check that the output Claude pasted is real and matches the step. Then commit the step, so the next one starts from a clean, green state. Repeat for the API step, which runs under `npm run test:emu`, and then the web step.

When a check fails inside a step, let Claude work the loop: read the error, fix, run again. That's what it's good at. But watch for two warning signs. The first is a fix that edits the test instead of the code. The second is a fix that reaches outside the step, such as changing a route while you're on the shared rule. Either one means stop, look, and steer. Say "Don't change the tests" in the prompt when the tests are the spec.

Each step follows the same rhythm: one step, one check, one diff, one commit. It feels slower than "build the feature." It isn't, because you rarely have to unwind anything.

## Correct course early: interrupt, rewind, or start over

You'll often see a wrong turn before Claude does. Maybe it starts editing `apps/web` during the shared-rule step, or it reaches for a float. Don't wait for it to finish. Anthropic's best-practices guide says no configuration replaces watching the first minute of a task and stepping in when Claude drifts. Steering early is cheap.

You have three tools, from lightest to heaviest.

**Interrupt.** Press `Esc` to stop Claude mid-action. It keeps the context, so you can explain what's wrong and continue. You can also type a correction and press `Enter` while Claude works. The message is queued, and Claude reads it within the same turn.

**Rewind.** Press `Esc` twice with an empty prompt, or run `/rewind`, to open the rewind menu. Every prompt that starts a turn creates a checkpoint. You can restore the code and the conversation, only the conversation, or only the code. You can also summarize part of the conversation once it has gone stale. Checkpoints survive when you resume a session.

Know what checkpoints don't cover. They don't track files changed by shell commands, such as `rm`, `mv` or `cp`. Subagent edits usually aren't restored. Edits you made by hand, or from another session, aren't tracked. And nothing can rewind a remote side effect, such as a deployment or a call to a real API. The [checkpointing docs](https://code.claude.com/docs/en/checkpointing) say it clearly: checkpoints are not a replacement for version control. Commit often, and git is your real safety net.

**Start over.** Sometimes the session itself is the problem. Anthropic's guidance is specific: after two failed corrections on the same issue, don't write a third. Run `/clear` and write one better prompt that folds in what you learned. The old session is full of failed attempts, and Claude keeps re-reading them. A clean context and a sharper prompt usually win.

Use `/clear` between tasks, too. When the receipt rule is merged, clear before you start the next ticket. The old conversation stays available through `/resume`.

### Pick up where you left off

Sessions are saved, so you can stop and come back. These are the commands you'll use most:

```bash
claude -n receipt-rule           # name a session at startup
claude --continue                # most recent session in this folder
claude --resume                  # pick a session from a list
claude --resume receipt-rule     # resume one by name
```

Inside a session, `/rename` names it and `/resume` switches to another one. Don't resume the same session in two terminals at once. Messages from both get mixed into one transcript. If you want to try a different approach from the same point, use `claude --continue --fork-session` to copy the history into a new session. The [sessions page](https://code.claude.com/docs/en/sessions) has the full list.

## Let Claude write the commit and the PR, then read both

Claude Code works directly with git. It stages changes, writes commit messages, creates branches, and opens pull requests. After the last step is green, the prompt can be this short:

```text
# Prompt
Commit with a descriptive message and open a PR.
```

Install and log in to the GitHub CLI, `gh`, first. Claude can work without it, but unauthenticated API calls often hit rate limits. When Claude opens the PR with `gh pr create`, Claude Code links the session to it. Later, `claude --from-pr 1234` finds the sessions linked to PR 1234.

Claude adds attribution to its commits and PRs, as a `Co-Authored-By` trailer. Your team can change that with the `attribution` setting. Decide once, as a team, and put it in shared settings.

A good PR tells a story. If you committed after each step, you already have one: rule, then API, then UI, then contract. Ask Claude to make the description match:

```text
# Prompt
Write the PR description from the commits. Explain the rule, where
it lives, and why the UI only shows it. List the tests added and
paste the final npm run typecheck and npm run test:emu output.
Note anything a reviewer should look at closely.
```

Then read both the description and the diff. Claude writes a convincing summary of what it meant to do. Your job is to check what it actually did. Chapter 11 shows how to add a fresh-context review before a human looks.

## Be specific: name the files, the limits, and the finish line

Most bad sessions start with a vague prompt. Claude fills every gap with a guess, and each guess is a place to go wrong. Compare these two:

```text
# Prompt
Add receipt validation to expenses.
```

```text
# Prompt
In apps/api/src/routes/expenses.ts, on submit, call
isReceiptRequired() from packages/shared/src/rules with the USD
amount. If it returns true and there's no receipt, reject the
request. Don't change draft saving. Add supertest cases for 7,500
and 7,501 cents. Done means npm run typecheck and npm run test:emu
pass. Paste both outputs.
```

The second prompt does four things. It **names the files**, so Claude doesn't search the whole repo. It **states the constraints**: use the shared rule, use the USD amount, leave drafts alone. It **names the edge cases** you care about. And it **defines done** with a command and evidence.

You don't have to write every prompt like the second one. During exploration, short, open questions are fine. But once Claude is changing code, specificity is the cheapest quality tool you have. If you're not sure what to specify, that's a sign you need to explore or plan first.

## Dos and don'ts

| Do | Don't |
| ---------------------- | ------------------ |
| Explore in plan mode before any non-trivial change. | Let Claude start editing before you understand the flow. |
| Edit the plan with `Ctrl+G` and answer its questions before approving. | Approve a plan you only skimmed. |
| Build one step at a time, with a check and a commit after each. | Ask for the whole feature in one prompt. |
| Watch the first minute, and press `Esc` the moment you see a wrong turn. | Wait for a long wrong run to finish. |
| Run `/clear` after two failed corrections and between tasks. | Keep pushing a session full of failed attempts. |
| Commit often; git is your real undo. | Rely on checkpoints for shell changes or remote side effects. |
| Read the PR description and the diff it describes. | Trust a summary you didn't check against the code. |

## Try it on Acme Expenses

1. In plan mode, run the exploration prompt from this chapter. Then ask for a plan for the receipt rule. Open it with `Ctrl+G`, answer its open questions, and approve it with manual edit approval.
2. Build only step 1, the shared rule and its unit tests. Confirm the tests cover 7,499, 7,500 and 7,501 cents. Commit it.
3. Start step 2, then press `Esc` partway through. Use `/rewind` to restore the code to before the step. Run `git status` to see what the rewind did and didn't undo.
4. Finish the feature, then ask Claude to commit and open a PR. Compare the PR description with `git log` and the diff. Fix anything the description claims that the code doesn't do.

## Remember

> **Explore, plan, then build in small steps that each end with a check you've seen pass.**
>
> - If the diff fits in one sentence, skip the plan.
> - Watch the first minute; after two failed corrections, `/clear`.
> - Commit after every green step; git is the real undo.
>
> *From The Principles:* Define "good" before you build; Change one thing and measure it.
