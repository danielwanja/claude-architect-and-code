# Chapter 1. Understand the Loop You're Steering

*Claude Code is not a faster autocomplete. It's an agent that works in a loop inside your repository, and you steer that loop. This chapter shows you how the loop works, what it spends, how to keep it safe, and how to run a first useful session on Acme Expenses.*

A solo consultant took over a booking system for a chain of fitness studios. On day one she opened Claude Code and typed, "Clean up the scheduling module." Twenty minutes later she had a large diff. Variables were renamed, two helpers were merged, and a time-zone conversion had quietly moved. Claude said it was done. Nothing told her whether it still worked, because the project had no tests Claude knew how to run.

She threw the diff away and started again. This time she asked questions first. "How does a booking become confirmed? Which files, which tests?" Claude traced the flow and found the test command in the README. It ran the suite and reported two tests that were already failing. Then she asked for one small change, with a clear finish line: the suite passes, and here is the output. The second session was slower to start and much faster to finish. The difference wasn't the model. It was how she steered the loop.

## Claude Code is a loop, not an autocomplete

When you give Claude a task, the docs describe three phases: gather context, take action, and verify results. In practice they blend. Ask why a test fails, and Claude finds the test file, reads it and the code it covers, then runs the test. It reads the error, edits the code, and runs the test again. Each result decides the next step.

The model alone can't do any of that. Claude Code is the layer around the model. It provides the tools and manages what the model sees. The docs call this layer the agentic harness. The built-in tools fall into a few groups:

- **File operations:** read, edit, create and rename files.
- **Search:** find files by pattern and search contents with regular expressions.
- **Execution:** run shell commands, servers, tests and git.
- **Web:** search the web and fetch documentation.
- **Code intelligence:** see type errors after edits and jump to definitions, when code intelligence plugins are installed.

Claude can also start subagents and ask you questions. The full list is in the [tools reference](https://code.claude.com/docs/en/tools-reference).

By default Claude can work in your project directory. Other paths need your permission. It also sees your terminal, your git state, your `CLAUDE.md` files, its auto memory, and any extensions you configure. Each new session starts with a fresh context window. Sessions are saved, so you can resume one later (Chapter 2 shows how).

You can interrupt the loop at any point. That's the steering. You don't write every line. You set the goal, watch the direction, and correct early.

### It runs where you already work

The same engine runs in the terminal, in VS Code, in JetBrains IDEs, in a desktop app, and on the web at claude.ai/code. Your repo's `CLAUDE.md`, settings and MCP servers work across all of them. This book uses the terminal, because every surface shares its ideas.

Install it with the native installer, then start it in your project:

```bash
curl -fsSL https://claude.ai/install.sh | bash   # macOS, Linux, WSL
cd acme-expenses
claude
```

On Windows, run `irm https://claude.ai/install.ps1 | iex` in PowerShell. Homebrew and WinGet packages also exist. The [overview](https://code.claude.com/docs/en/overview) lists every option.

## Keep the context focused on one task

Everything Claude knows during a session sits in its context window. That includes your messages, every file it read, every command's output, your `CLAUDE.md`, and tool definitions.

Older advice treated that window as the scarce budget to manage aggressively. That's no longer the main concern. Current models have very large windows, and Claude Code compacts the conversation automatically before it fills, so running out is rare. Anthropic's best-practices guide now lists "manage it aggressively" among the habits you can stop.

Focus still matters, for two reasons. A context that holds only the current task gets you better answers. And each request carries the whole conversation. Pile three unrelated tasks into one session, and every turn of a fourth pays for all three. The habit that follows is simple: run `/clear` between unrelated tasks.

A few commands show you what's there:

- `/context` shows what is using space right now.
- `/clear` starts a fresh conversation. The old one stays available through `/resume`.
- `/compact` summarizes the conversation. You can add a focus, such as `/compact Focus on the API changes`.
- `/btw` asks a quick side question that never enters the history.
- `/usage` shows what your sessions cost and where it went.

When Claude Code compacts, it clears older tool output first, then summarizes if needed. Detailed instructions from early in the session can be lost. That's why lasting rules belong in `CLAUDE.md`, not in your first message. Chapter 3 covers where each kind of context belongs.

## Permission modes decide when Claude stops to ask

Claude acts on your machine, so it needs rules about when to ask first. Permission modes set the baseline. Here they are by what they do:

| Mode | Runs without asking | Good for |
| --------------- | ---------------- | --------- |
| Manual (`default`) | Reads only | New repos, risky work |
| `acceptEdits` | Reads, edits, common file commands | Edits you'll review |
| `plan` | Reads; doesn't edit source files | Exploring, planning |
| `auto` | Everything, with background checks | Daily work you verify |
| `dontAsk` | Pre-approved tools; the rest is denied | Locked-down CI |
| `bypassPermissions` | Everything | Isolated VMs only |

In auto mode, a separate classifier model reviews most actions in the background and blocks risky ones. In current versions, auto is the starting mode for terminal and VS Code sessions. The mode formerly called default is now labeled Manual. Defaults shift between releases, so check the [permission modes page](https://code.claude.com/docs/en/permission-modes) for what applies to you. Note that the docs say plainly that auto mode doesn't guarantee safety. It reduces prompts. It doesn't replace your review.

Press `Shift+Tab` to switch modes. From auto, the first press goes to Manual. Then the cycle runs Manual, `acceptEdits`, `plan`. You can also pick a mode at launch with `claude --permission-mode plan`. The `bypassPermissions` mode appears only if you enabled it at launch, and `dontAsk` never appears in the cycle.

On top of modes, you can write allow, ask and deny rules in `.claude/settings.json`. Here's a small start for Acme:

```json
{
  "permissions": {
    "allow": ["Bash(npm run *)", "Bash(git commit *)"],
    "deny": ["Bash(git push *)", "Read(./.env)", "Read(./.env.*)"]
  }
}
```

Deny rules win over allow rules, at every level. One warning: Bash and Read deny rules are not a security boundary. A script can still open a file a Read rule denies. The real boundary is the sandbox, which is off by default. Chapter 11 covers rules, hooks and the sandbox in depth.

## Give Claude a way to check its own work

If you take one habit from this book, take this one. Give Claude a check it can run, and make it run that check before it says it's done.

Anthropic's best-practices guide frames it as the difference between a session you have to watch and one you can walk away from. Claude stops when the work looks finished. Without a runnable check, "looks finished" is the only signal it has. Then you become the verification loop, reading every line to find out whether it works.

Acme's checks are the same scripts in every chapter:

```bash
npm run typecheck
npm test           # unit tests (Vitest)
npm run test:emu   # API + rules tests in the emulators
npm run test:e2e   # Playwright end-to-end tests
npm run lint
```

Put the check in the prompt, and ask for evidence, not a claim:

```text
# Prompt
Fix the failing test in apps/api/test/expenses.test.ts.
Don't edit the test. Done means npm run typecheck and
npm run test:emu both pass. Paste the last lines of each output.
```

The docs describe stronger gates for when a prompt isn't enough. From lightest to strongest:

1. State the check in the same prompt, as above.
2. Set a `/goal` condition for the session. A separate evaluator re-checks it after every turn.
3. Add a Stop hook, a script that blocks Claude from finishing until a check passes.
4. Have someone who didn't write the code review it. `/code-review` does this in a fresh subagent that never saw your conversation.

Claude Code also ships a bundled `/verify` skill that builds the app, runs it, and observes the result. For UI work, a screenshot or a Playwright run is a check too. Chapter 7 makes your tests strong enough to trust, and Chapter 11 turns the gates into rules.

## Know where Claude shines and where it stalls

Claude is very good at some things. It reads unfamiliar code fast and explains it in plain words. It makes mechanical changes across many files without getting bored. It writes tests that match your existing style, because it reads your current tests first. It runs the fix loop tirelessly: run, read the error, edit, run again. And it handles git chores well, from commit messages to pull requests.

It stalls in predictable ways. Each one has a fix you control:

| Symptom | Likely cause | What to do |
| ------------- | ----------- | ----------------- |
| Big, wandering diff | Vague goal | Name files and a finish line |
| Plausible but wrong rule | Missing context | Put the rule in `CLAUDE.md` |
| "Done," but it isn't | No feedback signal | Give it a check to run |
| Forgets early decisions | Very long session | `/clear`, or hand off a plan |
| Reads files for ages | Unscoped exploration | Narrow the question |
| Same mistake after fixes | Polluted context | `/clear` and rewrite the prompt |

The last row comes straight from Anthropic's guidance. If you've corrected Claude twice on the same issue and it's still wrong, the session is full of failed attempts. Clear it and start again with a better first prompt. It feels wasteful. It's usually the fastest path.

## Your first session on Acme: ask before you change anything

Your first session should change nothing. You're learning the repo, and you're learning how Claude reads it. Here is a workflow that takes about fifteen minutes.

1. **Start in plan mode.** Run `claude --permission-mode plan` in the repo root. Plan mode lets Claude read files and run read-only commands, but it doesn't edit your source files.
2. **Ask for a tour.** Get the big picture before any details.
3. **Ask one precise question.** Pick a rule you care about and make Claude trace it end to end.
4. **Check its answer.** Open two or three files it cited. Did it read them right?
5. **Run the checks.** Press `Shift+Tab` to leave plan mode, and keep pressing until you reach Manual. Let Claude run the tests, approving each command.
6. **Look at the context.** Run `/context` to see what the session loaded and read.

Start with the tour:

```text
# Prompt
Give me a tour of this repo. What does each workspace do? How do
apps/web and apps/api talk to each other? Where do business rules
live? Cite file paths. Don't change anything.
```

Then trace one rule:

```text
# Prompt
How is approval decided today? Trace an expense from submit to
approved: files, rule functions, and the tests that cover each
step. Flag anything that contradicts CLAUDE.md.
```

That last line matters. If Claude finds an approval check written inline in `apps/api/src/routes/expenses.ts`, you've learned something real. The rule is supposed to live only in `packages/shared/src/rules/`. A first session that finds a duplicated rule has already paid for itself.

Then ask for the baseline:

```text
# Prompt
Run npm run typecheck and npm test. Summarize what passes and
what fails, with the failing test names. Don't fix anything yet.
```

Now you know the state of the repo before your first change. If a test was already red, you won't blame the next diff for it. You can also type `!` followed by a command to run it yourself, such as `git log` to see recent history. When you're done exploring, run `/clear` before you start real work.

### Choose a model for the task

Run `/model` to see the models your account offers. The common aliases are `sonnet`, `opus` and `haiku`. There's also `opusplan`, which uses Opus while you plan and Sonnet while Claude builds. The default depends on your plan and provider, so check `/model` for current options rather than trusting a book.

Anthropic's cost guidance gives a simple rule. Sonnet handles most coding tasks well and costs less. Save Opus for complex architecture decisions and long multi-step reasoning. Use Haiku for simple subagent jobs. In the picker, `/model` saves your choice as the default; press `s` to switch for this session only. You can also start with `claude --model sonnet`.

Pick the model at the start of a task, not halfway through. Switching models invalidates the prompt cache, so a mid-task switch costs more. For a single hard turn, keep the model and raise the effort instead. Use `/effort` to set a level, or include `ultrathink` in one prompt to ask for deeper reasoning on that turn only. See the [model configuration page](https://code.claude.com/docs/en/model-config) for the current levels.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Start a new repo in plan mode and ask questions first. | Open with "clean up this module" and hope. |
| Give every task a check Claude can run. | Accept "done" without seeing command output. |
| Run `/clear` between unrelated tasks. | Pile unrelated tasks into one long session. |
| Pick a permission mode on purpose and know what it allows. | Treat auto mode as a substitute for review. |
| Run `/clear` after two failed corrections. | Keep correcting the same mistake in a polluted session. |
| Choose the model at the start of a task. | Flip models mid-task without a reason. |

## Try it on Acme Expenses

1. Start Claude Code with `claude --permission-mode plan` in the Acme repo. Ask for the tour prompt above. Then open three files it cited and check that its summary is accurate.
2. Ask Claude to trace the approval rule from submit to approved. Note every file it names. Is any rule written outside `packages/shared/src/rules/`?
3. Leave plan mode and cycle to Manual with `Shift+Tab`. Ask Claude to run `npm run typecheck` and `npm test` and report failures without fixing them. Then run `/context` and note what used the most space.
4. Run `/model` and switch to a different model for this session only. Ask the same tracing question in a fresh session with `/clear`, and compare the answers.

## Remember

> **Steer the loop: give Claude a clear goal, the right context, and a check it must pass before it's done.**
>
> - Ask before you change; your first session should edit nothing.
> - Focused context answers better and costs less; clear it between tasks.
> - "Done" means command output you've seen, not a claim.
>
> *From The Principles:* Verify it or contain it; Grant the least capability, and authorize every hop.
