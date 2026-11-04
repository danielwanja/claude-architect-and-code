# Introduction: From Typing Code to Directing It

You already know how to write software. This book is about a second job that now sits next to the first. You direct an agent that reads, writes, runs and checks code in your repository, and you decide what "done" means.

That agent is Claude Code, in your terminal, your IDE, a desktop app or the browser. The skill you'll build isn't clever prompting. It's setting up the work so the agent can succeed, then proving that it did.

## Who this book is for

You write software for a living, in whatever language your work needs. You may be new to Claude Code, or you may use it every day. Either way, you've likely met the moments this book is about: a confident "done" that wasn't, a rule Claude kept forgetting, a diff too big to review, a long run that wandered off.

The fix is a handful of habits: instructions Claude reads, permissions you trust, checks it can run, and reviews that keep up with it. They work the same alone or on a team, and on a Rails, Django or Go codebase as much as a TypeScript one.

You want playbooks you can try this week on your own code, not theory.

## What "verify" means in this book

"Verify" is the book's core idea. Anthropic's best-practices guide for Claude Code is direct about it: give Claude a check it can run, one that comes back pass or fail. Without one, Claude stops when the work merely looks finished, and you become the test suite.

In this book, a change is verified when all four of these are true:

1. **A check that can fail was run:** the typecheck, the tests that cover the change, and for UI work the running app or an end-to-end test.
2. **Claude showed evidence.** It pasted the command and its output. "The tests pass" without output doesn't count.
3. **The check fits the risk.** A shared rule needs unit and API tests. An access rule needs tests for the denied cases. A new screen needs an end-to-end test or a look at the running app.
4. **You read the diff.** Claude writes the code. A human owns the merge.

Chapter 4 makes "done" wait for the checks. Chapter 5 enforces the rules that can't have exceptions.

## How to read this book

The book has three parts:

- **Part I, Working With Claude Code (Chapters 1 to 5):** the loop, the workflow, context, checks and enforced rules.
- **Part II, The Playbooks (Chapters 6 to 10):** a feature slice and a rule change, an outside API, your own API's contract, a legacy migration, and one long run.
- **Part III, Working as a Team (Chapters 11 and 12):** review, and rolling it out to a team and CI.

Pick your path:

- **Everyone:** read Part I in order. Every playbook assumes it.
- **Pick by job:** once Part I is done, the playbooks are independent. Read the one that matches this week's work.
- **Team leads:** read Part III, then skim the playbooks your team will run.
- **Short on time:** read Chapters 1 and 2, and try their exercises.
- **Safe to skip:** cloud-provider setup (Chapter 12 gives a link) and the Firebase details behind the example app (they live in the repo's README).

The appendices hold the Claude Code checklist (Appendix A), prompt recipes, starter templates, planning templates and a quick reference. The last page is the checklist on one page; keep it by your keyboard.

## How each chapter works

Chapters 1 to 12 share one shape, so you always know where to look:

1. An opener says what you'll be able to do, and **You'll set up** lists what the chapter adds.
2. A short, illustrative story shows a team hitting the problem.
3. A handful of sections teach the moves. Each ends with **In your repo:**, one action you can take on your own codebase.
4. Each Part II playbook adds **When to use this playbook** and **The moves at a glance**, and ends with what to enforce and how you know it worked.
5. **Checklist for your repo** lists the chapter's items, word for word from Appendix A.
6. **Try it** has exercises. The one labeled **On your own repo** needs nothing but your code. The ones labeled **On Acme Expenses** use the example app.
7. **Remember** gives the one rule to keep, with the companion book's principles behind it.

Prompts appear in their own blocks, each with a line saying when to use it, and they always start with a `# Prompt` line:

```text
# Prompt
Read apps/api/src/routes/expenses.ts and the tests next to it.
Don't change anything yet. Tell me how approval is decided today.
```

The `# Prompt` line is a label; you don't type it.

## Meet Acme Expenses, the app you'll practice on

Acme Expenses is a small, fictional expense app, big enough to have real layers and real rules. Employees submit expenses, foreign currencies are converted to USD, managers approve, and Finance also approves anything over $2,500. It's a TypeScript monorepo with a React web app, an Express API on Cloud Functions for Firebase, and shared rules both sides import; its ancestor, an AngularJS and PHP app, is waiting to be migrated. The code is open source at [github.com/danielwanja/acme-expenses](https://github.com/danielwanja/acme-expenses). Its tags follow the chapters, so you can check out the state a chapter starts from or ends on. You don't need a live Firebase project: the emulators cover the dev loop. You don't need to know the stack either. The examples are short, and each one shows a move you can make in any language.

## Claude Code changes fast; trust the docs

Claude Code ships updates often, so this book avoids version numbers on purpose; the ideas will outlast the keystrokes. Run `claude --version` to see what you have and `claude update` to update. Appendix E collects the labels and limits that change most, on one page you can check against the docs. If this book and the [official docs](https://code.claude.com/docs/en/overview) disagree, trust the docs.

Advice ages too. The best-practices guide ends with a "What you can stop doing" table of retired habits; reread it now and then, and treat this book's advice the same way.

One recommendation is this book's own: start on the Opus tier, the default model, and steer with effort rather than by switching models. Drop to Sonnet or Haiku for narrow, cheap work such as simple subagents. Chapter 1 explains why, and `/model` shows what your plan offers.

## A companion to The Principles

This book is a hands-on companion to *Architecting with Claude: The Principles*, which explains how to design systems with AI in them through twelve principles. You don't need it. Each chapter's "From The Principles" line names the one or two principles it puts into practice.

Open a terminal in your repo, or in your copy of Acme Expenses. Chapter 1 starts your first real session.
