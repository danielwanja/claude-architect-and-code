# Chapter 2. Explore, Plan, Build, Verify, Commit

*This is the workflow you'll use for almost every real change: explore, plan, build in small checked steps, and commit. It also shows how to write a prompt Claude can't misread, and how to steer when a session goes sideways.*

**You'll set up:** a named session, a plan you edited before approving, and the rhythm of one step, one check, one commit.

A developer at a logistics startup got a ticket: deliveries over a certain value need a signature on drop-off. Claude Code added a signature pad to the driver app, and the tests passed. A week later, support found high-value parcels marked delivered with no signature. The partner integration posted straight to the API, which had never heard of the rule.

On the next ticket she changed the order. First she asked Claude how a delivery became "delivered," on every path. Then she read its plan, which named every path and asked a question she hadn't thought of. The code took as long as before. The rework took none.

## Run the five steps when the change matters

Anthropic's best-practices guide for Claude Code asks for three things: tell Claude what it can't see, give it a check to run, and enforce the rules that can't have exceptions. This book's five steps do all three:

1. **Explore.** Claude reads the code the change touches and explains it. Nothing changes.
2. **Plan.** Claude writes a plan. You read it, edit it and approve it.
3. **Build.** Claude builds the plan one step at a time.
4. **Verify.** After each step, Claude runs the checks and shows the output.
5. **Commit.** Claude writes the commits and the pull request. You read both.

The running feature is a new Acme rule: **an expense over $75 needs a receipt image before it can be submitted.** Drafts can still be saved without one. It touches the shared rules, the API and the web form, so it's big enough to go wrong.

**In your repo:** run one multi-layer ticket from your backlog through all five steps this week.

## Be specific: name the files, the limits, and the finish line

Most bad sessions start with a vague prompt, and Claude fills every gap with a guess. Use it when Claude is about to change code: compare these two.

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

The second prompt names the files, states the constraints (shared rule, USD amount, drafts untouched), names the edge cases and defines done with a command and the evidence to paste.

If two designs are reasonable and you care which one Claude picks, say so up front; it can't read that preference from the code. During exploration, short open questions are fine.

### Hand over what you have

If you already have what Claude needs, hand it over instead of describing it:

- **A file.** Type `@` and a path, such as `@apps/api/src/routes/expenses.ts`, to put its contents in your message.
- **An image.** Paste a screenshot of the design or the error into the prompt.
- **Command output.** From your shell, `cat error.log | claude -p "what's going on here"` pipes it into a separate, one-off run. Inside a session, run the command with `!`, as in `!npm run test:emu`.

### Say "be ambitious" when you want the fuller version

Claude reads a request conservatively and builds the smallest thing that satisfies it. Anthropic's guide suggests saying "be ambitious" and naming the extras: that's scope, which only you know. Use it when you want the edge cases and the follow-on, not just the core:

```text
# Prompt
Add the receipt hint to the expense form in apps/web/src. Be
ambitious: show it as soon as the USD amount passes $75, handle
the upload's empty, loading and error states, and keep the form
usable from the keyboard.
```

**In your repo:** rewrite your last vague prompt with files, constraints, edge cases and a done command.

## Explore, then plan in plan mode

Plan mode lets Claude read files and run commands to explore, but not edit your source. Enter it with `claude --permission-mode plan`, with `Shift+Tab` in a session, or by starting one prompt with `/plan` ([common workflows](https://code.claude.com/docs/en/common-workflows)).

### Explore before you plan

Start in plan mode, so nothing changes while you look around:

```bash
claude --permission-mode plan
```

Use it when you're about to change code you don't know well. Name the places you know, and ask for the rest:

```text
# Prompt
Read packages/shared/src/rules, apps/api/src/routes/expenses.ts,
and the expense form in apps/web/src. Don't change anything.
Explain how submission works today: where the amount is converted
to USD, where validation happens, and which tests cover each part.
Is there any other path that can submit an expense?
```

Read the answer like a code review. Did Claude find the USD conversion, and the partner API's path? Ask follow-ups until you could explain the flow to a teammate.

### Edit the plan before you approve it

Use it when you're ready for a plan you can review:

```text
# Prompt
Plan this change: an expense whose USD amount is over $75 can't
be submitted without a receipt image. Drafts can still be saved
without one. Put the rule in packages/shared/src/rules and use it
from the API and the web form. List the files you'll change, the
tests you'll add, and the commands you'll run to verify. Ask me
about anything unclear.
```

A good plan says what changes, file by file; where the rule lives and who calls it; which tests and commands prove each step; and what's out of scope. Here's an excerpt:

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

The rule lives in one place and two layers call it: the UI explains, the server enforces. The plan names the boundary cases and asks instead of guessing.

When the plan is ready, Claude Code asks whether to approve it and let auto mode run, approve it and review each edit, or keep planning (Appendix E has the labels).

Before you choose, press `Ctrl+G` to open the plan in your editor. Answer its questions, fix what you disagree with, then approve. `Shift+Tab` leaves plan mode without approving.

Expect questions. Plan mode now asks you more often before it plans when what you want is unclear, and Claude decides on its own whether to send the Explore and Plan subagents ahead. Answer them; each one is a guess it didn't make.

One trap in newer terminals: in fullscreen mode, `/plan` can open the plan in a sidebar instead, and then you stay in your current mode, so Claude may edit while it plans. When you need the read-only guarantee, start with `claude --permission-mode plan`, which always enters plan mode.

For a long run, a written brief often beats plan mode, because it outlasts the conversation (Chapter 10).

### Let Claude interview you when the ask is fuzzy

Sometimes product said "receipts for big expenses," and that's all you have. Anthropic's guide suggests having Claude interview you, often with multiple-choice questions, until it could write the spec. Use it, outside plan mode, when the ask is still one sentence from someone else:

```text
# Prompt
I want to require receipts on large expenses. Interview me about
it before you plan anything. Ask about thresholds, currencies,
drafts, existing expenses and error messages. Then write the
answers to SPEC.md.
```

Then run `/clear` and build from `SPEC.md` in a fresh session, with a clean context and a written definition of done. Keep the file for the reviewer. Chapter 6 grows it into a slice spec.

### Skip the plan when the diff fits in a sentence

If you can describe the diff in one sentence, such as "Rename the Submit button to Send for approval," skip the plan: ask, then read the diff. The receipt rule touches three layers, so it gets a plan.

**In your repo:** for your next multi-file change, ask for a plan in plan mode and change at least one line with `Ctrl+G` before you approve.

## Build in small steps, and check each one

Approving the plan doesn't mean "build all of it." Ask for one step at a time, each ending with a check, so diffs stay readable and a wrong turn costs one step.

Use it when you start each step of an approved plan:

```text
# Prompt
Do step 1 of the plan only: the shared rule and its unit tests.
Run npm test and npm run typecheck and paste the output.
Then stop and wait for me.
```

Claude writes the rule and a table test; check that the boundary rows match the plan. Read `git diff`, check that the pasted output matches the step, and commit, so the next step starts green. Repeat for the API and web steps.

When a check fails, let Claude work the loop: read the error, fix, run again. But watch for two warning signs:

- **A fix that edits the test** instead of the code.
- **A fix that reaches outside the step**, such as changing a route during the shared-rule step.

Either one means stop and steer. When the tests are the spec, say "Don't change the tests"; Chapter 4 shows how to lock them.

The rhythm is one step, one check, one diff, one commit. It feels slower than "build the feature," but you rarely unwind anything.

**In your repo:** on your next feature, commit after each green step instead of once at the end.

## Correct course early: interrupt, rewind, or start over

You'll often see a wrong turn before Claude does: it edits `apps/web` during the shared-rule step, or reaches for a float. Watch the first minute, and step in the moment it drifts. Three tools, lightest first:

- **Interrupt.** Press `Esc` to stop Claude mid-action. It keeps the work so far, so you can redirect. Or type a correction and press `Enter` while Claude works; it reads the queued message within the turn.
- **Rewind.** Press `Esc` twice on an empty prompt, or run `/rewind`, to open the rewind menu. Every prompt makes a checkpoint, and you can restore the code, the conversation or both. That makes the bolder approach cheap to try.
- **Start over.** After two failed corrections on the same issue, don't write a third. The session now holds two failed attempts that Claude keeps re-reading. Run `/clear` and write one better prompt that folds in what you learned.

`/clear receipt-rule` names the session you're leaving, so you can come back to it. For a quick side question, `/btw` answers without adding to the history.

### What checkpoints don't cover

Checkpoints are a convenience, not version control. They miss these:

- **Files only the shell touched.** Once Claude has edited a file with its file tools, `/rewind` also undoes later shell changes to it. A file that only `rm`, `mv` or a script changed isn't restored.
- **Subagent edits.** They usually aren't restored.
- **Other hands.** Your own edits, or another session's, aren't tracked.
- **Remote side effects.** Nothing rewinds a deploy, emulator data a test wrote, or a call to a real API.

The [checkpointing docs](https://code.claude.com/docs/en/checkpointing) say the same: checkpoints don't replace version control. Commit often; git is the real undo.

### Pick up where you left off

Sessions are saved, so you can stop and come back:

```bash
claude -n receipt-rule           # name a session at startup
claude --continue                # most recent session in this folder
claude --resume                  # pick a session from a list
claude --resume receipt-rule     # resume one by name
```

Inside a session, `/rename` names it and `/resume` switches to another. Don't open one session in two terminals; both write into one transcript. The [sessions page](https://code.claude.com/docs/en/sessions) has the rest.

**In your repo:** the next time a correction fails twice, `/clear` with a session name and write one better prompt.

## Let Claude write the commit and the PR, then read both

Claude Code stages, commits, branches and opens pull requests. Use it when the last step is green:

```text
# Prompt
Commit with a descriptive message and open a PR.
```

Install and sign in to `gh` first; then Claude opens pull requests and reads review comments without any explanation from you. A PR opened with `gh pr create` is linked to the session, and `claude --from-pr 1234` finds it later. Claude adds a `Co-Authored-By` trailer; the `attribution` setting changes it, so decide once, as a team.

Per-step commits already tell a story: rule, API, UI, contract. Use it when you want the description to tell it too:

```text
# Prompt
Write the PR description from the commits. Explain the rule, where
it lives, and why the UI only shows it. List the tests added and
paste the final npm run typecheck and npm run test:emu output.
Note anything a reviewer should look at closely.
```

Then read the description and the diff. Claude summarizes what it meant to do; you check what it did. Chapter 11 adds a fresh-context review.

**In your repo:** have Claude write your next PR description, then check each claim against the diff.

## Checklist for your repo

- [ ] If the diff fits in one sentence, skip the plan; otherwise read and edit the plan first.
- [ ] If the ask is fuzzy, have Claude interview you and write a spec, then build in a fresh session.
- [ ] Name the files, the constraints, the edge cases and the command that proves done.
- [ ] Say which approach you prefer, and say "be ambitious" when you want the fuller version.
- [ ] Hand over what you have: `@` a file, paste a screenshot, pipe error output into `claude -p` or run the command with `!` in the session.
- [ ] After two failed corrections, `/clear` and write one better prompt.
- [ ] Build in small steps, and commit after each green step; git is the real undo.

## Try it

1. **On your own repo:** write the specific prompt for a one-sentence task and for a multi-file task from your backlog. Run only the second through plan mode, and edit its plan with `Ctrl+G` before you approve.
2. **On Acme Expenses:** in plan mode, explore, then plan the receipt rule. Answer its open questions, approve with manual edit approval, and build step 1. Confirm the tests cover 7,499, 7,500 and 7,501 cents, and commit.
3. **On Acme Expenses:** start step 2, press `Esc` partway through, and `/rewind` the code. Run `git status` to see what the rewind did and didn't undo.

## Remember

> **Explore, plan, then build in small steps that each end with a check you've seen pass.**
>
> - If the diff fits in one sentence, skip the plan.
> - Watch the first minute; after two failed corrections, `/clear`.
> - Commit after every green step; git is the real undo.
>
> *From The Principles:* Define "good" before you build; Change one thing and measure it.
