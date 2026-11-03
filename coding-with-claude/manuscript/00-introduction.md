# Introduction: From Typing Code to Directing It

You already know how to write software. This book is about a second job that now sits next to the first one. You direct an agent that reads, writes, runs and checks code in your repository, and you decide what "done" means.

That agent is Claude Code. It reads your codebase, edits files, runs commands, and works with git and the tools you already use. It runs in your terminal, in VS Code and JetBrains, in a desktop app, and in the browser. The skill you'll build here is not clever prompting. It's setting up the work so the agent can succeed, then proving that it did.

## Who this book is for

You're a working developer. You're comfortable with TypeScript, React and Node. You've used an AI assistant a little, maybe for a regex or a quick function. But you've never set up Claude Code for real team work: shared instructions, sensible permissions, tests the agent can run, and reviews you trust.

You want playbooks you can try this week, not theory. So every chapter works on the same codebase, uses real commands and real configuration, and ends with exercises. If you only have an hour, read Chapter 1 and Chapter 2, then try the exercises. That alone will change how your next session goes.

The book has three parts. Part I (Chapters 1 to 3) explains how Claude Code works: the agent loop, the core workflow, and context. Part II (Chapters 4 to 10) holds the playbooks: modernizing a legacy app, building on other people's APIs, building your own API, tests, shipping a whole feature slice, changing a business rule everywhere it lives, and, at the other extreme, handing Claude a whole application or migration in one long run. Part III (Chapters 11 and 12) covers review, safety and rolling Claude Code out to a team. The appendices collect prompt recipes, templates, a slice spec, a pre-merge checklist and a whole-pie brief. A glossary closes the book.

## Meet Acme Expenses, the app you'll build on

Every chapter uses one running example: Acme Expenses. Acme is a fictional company, and the app is small on purpose. It's big enough to have real layers, real rules and real bugs, and small enough to hold in your head.

The flow is simple. Employees create an expense with an amount, currency, category, date, note and receipt image. Then they submit it. Their manager approves or rejects it. Approved expenses are exported to the accounting system.

The business rules are where things get interesting:

- Amounts are stored as integer minor units (cents) plus an ISO 4217 currency code. Never floats.
- Foreign-currency expenses are converted to the company currency (USD) at submission, using an external exchange-rate API. The rate and its date are stored with the expense.
- Approval comes in three tiers, all measured on the USD amount:
  - **Up to $75:** no receipt needed, and the expense is approved automatically when it's submitted (`approvedBy: "auto"`). About 1 in 20 of these gets `spotCheck: true`, so the manager reviews a sample after the fact.
  - **Over $75, up to $2,500:** a receipt is required, and the manager approves.
  - **Over $2,500:** a receipt is required, the manager approves, then Finance does (Chapter 9 adds this tier).
- An employee can't approve their own expense. Only drafts can be edited.
- Status moves `draft → submitted → approved | rejected → exported`. An auto-approved expense goes straight from `draft` to `approved`.

All of these rules live in one place, `packages/shared/src/rules/`. The UI and the API import them. Nothing re-implements them. You'll see why that matters in almost every chapter.

The full Acme Expenses code is open source at [github.com/danielwanja/acme-expenses](https://github.com/danielwanja/acme-expenses). It has one tagged commit per chapter (`ch01-03` is the starting app for Chapters 1 to 3, `ch02` adds Chapter 2's receipt rule, and Chapter 10, whose long run you do on your own branch, has none), so you can check out the state a chapter starts from or ends on. This book's sources, build scripts and references, along with *The Principles*, live at [github.com/danielwanja/claude-architect-and-code](https://github.com/danielwanja/claude-architect-and-code).

Acme also has its own versioned REST API, served under `/api/v1/...`. Accounting partners use it to list approved expenses and mark them exported. And Acme has history: its original expense tool is an AngularJS 1.x single-page app with a PHP back end and a MySQL database. Chapter 4 migrates it, screen by screen.

### The stack

The new Acme runs on a stack many teams will recognize:

- An npm-workspaces monorepo on Node.js 24 LTS, in strict TypeScript.
- `apps/web`: a Vite + React single-page app, served by Firebase Hosting. It loads server data through TanStack Query.
- `apps/api`: a plain Express 5 app wrapped in one Cloud Functions for Firebase (2nd gen) HTTPS function named `api`. A Hosting rewrite sends `/api/**` to it. Middleware verifies Firebase Auth ID tokens.
- `packages/shared`: Zod schemas and types (the single contract), the business rules, and a generator that writes a committed OpenAPI 3.1 file, `openapi.yaml`.
- Firestore for data, with Security Rules in `firestore.rules`.
- ky for HTTP calls, in the browser and to outside services. Chapter 5 explains why Acme uses libraries for that plumbing instead of writing its own.
- Tests with Vitest, supertest, `@firebase/rules-unit-testing` and Playwright. Everything runs locally against the Firebase Local Emulator Suite.

Claude Code connects to two MCP servers, Firebase and Playwright, through a checked-in `.mcp.json`. Chapter 3 sets them up.

Here is the repository you'll work in. It grows a `.claude/` folder in Chapter 3.

```text
acme-expenses/
├── .mcp.json               # firebase + playwright MCP servers
├── .nvmrc                  # 24
├── CLAUDE.md
├── firebase.json           # hosting, functions, firestore, emulators
├── .firebaserc
├── firestore.rules
├── firestore.indexes.json
├── package.json            # workspaces: apps/*, packages/*, tools/*
├── apps/
│   ├── web/                # Vite + React SPA
│   │   ├── src/            # http.ts (ky), queryClient.ts, queries/
│   │   ├── e2e/            # Playwright specs
│   │   └── playwright.config.ts
│   └── api/                # Cloud Functions for Firebase source
│       ├── src/
│       │   ├── index.ts    # onRequest(app), trigger, defineSecret
│       │   ├── app.ts      # Express 5 app, no firebase-functions imports
│       │   ├── middleware/auth.ts
│       │   ├── routes/expenses.ts
│       │   └── services/   # fx-client.ts (ky), fx-rates.ts, others
│       ├── test/           # Vitest + supertest
│       ├── .env            # non-secret params
│       ├── .secret.local   # emulator-only secrets (git-ignored)
│       └── package.json    # "engines": { "node": "24" }
├── packages/
│   └── shared/             # Zod schemas, types, OpenAPI generator
│       ├── src/
│       │   └── rules/      # business rules: approval, money
│       └── openapi.yaml    # generated, committed (OpenAPI 3.1)
├── tools/
│   └── approvals-mcp/      # MCP server for pending approvals (Chapter 6)
└── tests/
    └── rules/              # Security Rules tests
```

The scripts at the root are the same in every chapter:

```bash
npm run dev        # web + api against the Firebase emulators
npm test           # unit tests (Vitest), all workspaces
npm run test:emu   # API + rules tests inside the emulators
npm run test:e2e   # Playwright end-to-end tests
npm run typecheck
npm run lint
```

You don't need a live Firebase project to follow along. The emulators cover the dev loop.

## How each chapter works

Chapters 1 to 12 share one shape, so you always know where to look.

1. An italic opener tells you what the chapter gives you.
2. A short story shows a team hitting the problem. The stories are illustrative, not case studies.
3. Four to six sections teach the practice, with workflows, prompts and configuration.
4. A **Dos and don'ts** table sums up the habits.
5. **Try it on Acme Expenses** gives you two to four exercises.
6. **Remember** gives you the one rule to keep, plus the principles from the companion book that the chapter puts into practice.

Prompts appear in their own blocks, and they always start with a `# Prompt` line:

```text
# Prompt
Read apps/api/src/routes/expenses.ts and the tests next to it.
Don't change anything yet. Tell me how approval is decided today.
```

The `# Prompt` line is a label for you. You don't type it. Everything below it is what you send to Claude.

Configuration files, such as `CLAUDE.md`, settings, Skills and subagents, are shown in the exact syntax the Claude Code docs use. Code snippets are short and elide the boring parts with `// ...`.

## What "verify" means in this book

You'll see the word "verify" on almost every page. It has a precise meaning here, and it's the most important idea in the book.

Anthropic's best-practices guide for Claude Code is direct about this. Hand Claude a check it can run, one that reports pass or fail: a test suite, a build, a screenshot to compare against. Without that, Claude stops when the work merely looks finished. In the guide's words, that makes you "the test suite."

In this book, a change is verified when all four of these are true:

1. **A check that can fail was run.** That means `npm run typecheck`, the tests that cover the change, and for UI work the app itself or `npm run test:e2e`.
2. **Claude showed evidence.** It pasted the command and its output. "The tests pass" without output doesn't count.
3. **The check fits the risk.** A shared rule change needs unit tests and `npm run test:emu`. A Security Rules change needs rules tests. A new screen needs an end-to-end test or a screenshot.
4. **You read the diff.** Claude writes the code. A human owns the merge.

The Acme `CLAUDE.md` bakes the first point into every session: run typecheck and the affected tests before saying a task is done. Chapter 7 shows how to make the checks strong enough to trust. Chapter 11 shows how to enforce them instead of asking nicely.

## Claude Code changes fast; trust the docs

Claude Code ships updates often. Commands get renamed, defaults change, new features land, and models improve. This book avoids version numbers on purpose, because they'd be stale before the ink dried.

When you read a command here, assume the idea will last longer than the exact keystrokes. Run `claude --version` to see what you have and `claude update` to update. Use `/model` to see the current model options. If something in this book disagrees with the official docs at [code.claude.com](https://code.claude.com/docs/en/overview), trust the docs.

Advice ages too, not only commands. Plenty of habits that helped with older models are now unnecessary, or even get in the way. Anthropic's best-practices guide ends with a "What you can stop doing" table that lists retired habits and why each one is gone. Read it now and then, and treat this book's advice the same way.

The same goes for the stack. Firebase, Node and the libraries here move on their own schedules. The book names major versions only where you need them.

## A companion to The Principles

This book is a hands-on companion to *Architecting with Claude: The Principles*. That book explains how to design systems with AI in them, through twelve principles. This one shows you how to build software with Claude Code, day to day.

You don't need to read the first book. Each chapter here ends with one line, "From The Principles," that names the one or two principles it puts into practice. If you've read the first book, that line connects the two. If you haven't, it's a short list of ideas worth a second look.

Open a terminal in your copy of Acme Expenses. Chapter 1 starts your first real session.
