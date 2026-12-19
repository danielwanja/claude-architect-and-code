# Chapter 1. Understand the Loop You're Steering

*Claude Code is an agent that works in a loop inside your repository, and you steer that loop. This chapter shows how the loop works, how permission modes and model settings shape it, and how to run a first session that changes nothing.*

**You'll set up:** nothing in the repo yet: a first read-only session, and a model and effort level you chose on purpose.

A solo consultant took over a booking system for a chain of fitness studios. On day one she typed, "Clean up the scheduling module." Twenty minutes later she had a large diff: renamed variables, merged helpers, and a time-zone conversion that had quietly moved. Claude said it was done. Nothing told her whether it still worked.

She threw the diff away and asked questions first. How does a booking become confirmed? Which files, which tests? Claude traced the flow, found the test command and reported two tests that were already failing. Then she asked for one small change with a clear finish line. The second session was slower to start and much faster to finish. The model hadn't changed. Her steering had.

## Claude Code is a loop, not an autocomplete

The docs describe three phases for every task: gather context, take action, verify results. In practice they blend. Ask why a test fails, and Claude reads the test and the code, runs the test, reads the error, edits the code and runs the test again. Each result decides the next step.

The model alone can't do any of that. Claude Code is the layer around the model that provides the tools and manages what the model sees; the docs call it the agentic harness. Its tools read, search and edit files, run commands and search the web. The [tools reference](https://code.claude.com/docs/en/tools-reference) has the full list.

Claude works in your project directory and sees your git state, your `CLAUDE.md` files and any extensions you add. Other paths need your permission. You can interrupt the loop at any point. That's the steering: you set the goal, watch the direction and correct early.

### It runs where you already work

The same engine runs in the terminal, in VS Code and JetBrains IDEs, in a desktop app and on the web, with the same repo setup. This book uses the terminal. Install it, then start it in your project:

```bash
curl -fsSL https://claude.ai/install.sh | bash   # macOS, Linux, WSL
cd acme-expenses
claude
```

On Windows, run `irm https://claude.ai/install.ps1 | iex` in PowerShell. The [overview](https://code.claude.com/docs/en/overview) lists the other install options.

**In your repo:** start `claude` in your project root and ask, "What can you see from here?" before you ask for anything else.

## Keep the context focused on one task

Everything Claude knows in a session sits in its context window: your messages, the files it read, command output and your `CLAUDE.md`. Running out is rare now, because Claude Code compacts the conversation before it fills.

Focus still matters. A context that holds only the current task gets better answers, and every request resends the whole conversation, so finished tasks keep costing.

So run `/clear` between unrelated tasks; the old conversation stays in `/resume`. Run `/context` to see what's using space. Anthropic's [best-practices guide](https://code.claude.com/docs/en/best-practices) ends with a "What you can stop doing" table, and treating the context window as your main constraint is the first habit on it. Chapter 3 shows where each kind of context belongs.

**In your repo:** skim the "What you can stop doing" table, and delete one old habit from your prompts or instruction files.

## Permission modes decide when Claude stops to ask

Permission modes set when Claude asks before it acts. Here they are by what they do:

| Mode | Runs without asking | Good for |
| --- | --- | --- |
| Manual (`default`) | Reads only | New repos, risky work |
| `acceptEdits` | Reads, edits, common file commands | Edits you'll review |
| `plan` | Reads; doesn't edit source files | Exploring, planning |
| `auto` | Most actions; a classifier checks risky ones | Daily work you verify |
| `dontAsk` | Reads and pre-approved tools; the rest is denied | Locked-down scripts and CI |
| `bypassPermissions` | Everything except deny and ask rules | Disposable containers only |

In auto mode, a separate classifier model checks actions before they run and blocks risky ones, such as a production deploy. New terminal and VS Code sessions start in auto mode; the [permission modes page](https://code.claude.com/docs/en/permission-modes) lists the current defaults. Auto mode cuts prompts. It doesn't guarantee safety, and it doesn't replace your review.

Press `Shift+Tab` in a session to cycle through the modes (Appendix E has the order), or pick one at launch with `claude --permission-mode plan` or `claude --permission-mode manual`.

Modes are personal settings. Chapter 5 adds allow, ask and deny rules that the whole team shares.

**In your repo:** press `Shift+Tab` until you reach plan mode, then back to the mode you started in, so you know the keys before you need them.

## Start on Opus, then turn effort up or down

A new session runs the default model, from the Opus tier, at medium effort. This book recommends keeping that starting point: Anthropic's best-practices guide says the default handles most coding well. Then match the work to the task with effort, not by hopping between models.

Effort is the main control for how hard Claude thinks; wording like "think hard" is now ordinary text. Change it with `/effort` in the session:

- **Raise it** when getting it right depends on cases that are easy to miss: a bug in code you didn't write, a flaky test, a schema change with many readers.
- **Lower it** for quick back-and-forth that you review step by step anyway: a first sketch, a brainstorm, a rename across a few files.
- **Keep the top level for rare, hard problems** that Claude works through without you. On ordinary tasks it overthinks.
- **Type `ultrathink` in one prompt** when only that turn needs deeper reasoning.

Drop to Sonnet or Haiku for narrow, cheap work. The usual case is a simple custom subagent: set `model: haiku` in its file (Chapter 3 shows one). The built-in Explore subagent follows your main model, so this works only for subagents you define. If you pay through the API or a cloud provider, watch `/usage` and use Sonnet for routine work.

Above Opus sits the Fable tier, the most capable models in Claude Code. No plan uses one by default; run `/model fable` to pick it. It pays off on work bigger than one sitting: a root-cause hunt, an outage, a whole-app run (Chapter 10). The docs suggest prompting it differently: describe the outcome rather than the steps, and skip reminders to test or double-check, because it verifies its own work with less prompting. A reminder is not a check, though. Give Fable the same tests, hooks and `/goal` conditions this book gives any model. On some plans Fable bills to usage credits rather than your included usage, and `/model` says so.

Choose the model at the start of a task. Switching mid-task invalidates the prompt cache, so the next request pays full price for the whole conversation.

Run `/model` to see the options on your plan ([model configuration](https://code.claude.com/docs/en/model-config) has the details). Then leave the defaults alone until a task costs more than it should. When it does, `/usage` shows where it went.

**In your repo:** before your next bug hunt in code you didn't write, run `/effort` and raise it; lower it again when you go back to routine work.

## Give Claude a way to check its own work

If you take one habit from this book, take this one. Give Claude a check it can run, and have it run that check before it says it's done.

Claude stops when the work looks finished. Without a check that comes back pass or fail, that's the only signal it has, and you become the test suite.

Use it when you ask for any change: put the check and the evidence in the prompt.

```text
# Prompt
Fix the failing test in apps/api/test/expenses.test.ts.
Don't edit the test. Done means npm run typecheck and
npm run test:emu both pass. Paste the last lines of each output.
```

A prompt is the lightest gate. Chapter 4 builds stronger ones, up to a `Stop` hook that won't let Claude finish until the check passes, and Chapter 5 enforces the rules that can't bend.

**In your repo:** find your fastest pass-or-fail command, and end your next prompt with "Done means `<command>` passes; paste the output."

## Know where Claude shines and where it stalls

Claude reads unfamiliar code fast, makes mechanical changes across many files, writes tests in your style and runs the fix loop tirelessly. It also stalls in predictable ways, and each one has a fix you control:

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| Big, wandering diff | Vague goal | Name files and a finish line |
| Plausible but wrong rule | Missing context | Put the rule in `CLAUDE.md` |
| "Done," but it isn't | No feedback signal | Give it a check to run |
| Reads files for ages | Unscoped exploration | Narrow the question |
| Same mistake after fixes | Polluted context | `/clear` and rewrite the prompt |

Chapter 2 shows what to do instead of a third correction.

**In your repo:** think of your last session that went wrong, find its row, and apply that fix next time.

## Your first session: ask before you change anything

Your first session should change nothing. You're learning the repo, and how Claude reads it:

1. **Start in plan mode.** Run `claude --permission-mode plan` in the repo root. Claude can read files and run commands to explore, but it can't edit your source.
2. **Ask for a tour.** Get the big picture before any details.
3. **Ask one precise question.** Pick a rule you care about and have Claude trace it end to end.
4. **Check its answer.** Open two or three files it cited. Did it read them right?
5. **Run the checks.** Press `Shift+Tab` until you're in Manual, or restart with `claude --permission-mode manual`. Let Claude run the tests, and approve each command.
6. **Look at the context.** Run `/context` to see what the session loaded.

The prompts below use Acme's paths. On your repo, swap in your own workspaces, rule and commands; the shape stays the same.

Use it when you open a repo for the first time:

```text
# Prompt
Give me a tour of this repo. What does each workspace do? How do
apps/web and apps/api talk to each other? Where do business rules
live? Cite file paths. Don't change anything.
```

Use it when one rule matters more than the rest:

```text
# Prompt
How is approval decided today? Trace an expense from submit to
approved: files, rule functions, and the tests that cover each
step. Flag anything that contradicts CLAUDE.md.
```

That last line matters. An approval check written inline in `apps/api/src/routes/expenses.ts` breaks Acme's rule that rules live in `packages/shared/src/rules/`. A first session that finds one has paid for itself.

Use it when you need to know the state of the repo before your first change:

```text
# Prompt
Run npm run typecheck and npm test. Summarize what passes and
what fails, with the failing test names. Don't fix anything yet.
```

Now a test that was already red won't be blamed on the next diff. To run a command yourself, type `!` and the command, such as `!git log --oneline`. Run `/clear` before real work.

**In your repo:** run the tour and baseline prompts on your own project, and write down every test that was already failing.

## Checklist for your repo

- [ ] Install Claude Code, and update it when the docs say a feature needs a newer version.
- [ ] Know how to switch permission modes: `Shift+Tab` in a session, or `--permission-mode` at launch.
- [ ] Start on the Opus tier; use Sonnet or Haiku for narrow, cheap work such as simple subagents.
- [ ] Skim the docs' "What you can stop doing" table, and drop the old habits it lists.
- [ ] Start clean: `/clear` between unrelated tasks, and name sessions you'll come back to.
- [ ] Explore unfamiliar code in plan mode before you ask for changes.
- [ ] Raise effort for easy-to-miss cases; lower it for quick back-and-forth.

## Try it

1. **On your own repo:** start `claude --permission-mode plan`, run the tour prompt, then open three files it cited and check three of its claims against them.
2. **On Acme Expenses:** in plan mode, ask Claude to trace the approval rule from submit to approved. Note every file it names. Is any rule written outside `packages/shared/src/rules/`?
3. **On Acme Expenses:** switch to Manual and run the baseline prompt. Then run `/context` and note what used the most space.

## Remember

> **Steer the loop: give Claude a clear goal, the right context, and a check it must pass before it's done.**
>
> - Ask before you change; your first session should edit nothing.
> - Start on the Opus tier, and turn effort up or down before you change models.
> - "Done" means command output you've seen, not a claim.
>
> *From The Principles:* Verify it or contain it; Grant the least capability, and authorize every hop.
