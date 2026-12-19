# References for Coding with Claude

**As of November 3, 2026.** Product pages change often, and some of these will have moved or changed by the time you read this. When a page and the book disagree, the page wins.

**These are the sources behind *Coding with Claude: A Developer's Playbook*: the official Claude Code docs, Anthropic's engineering articles, and the official docs for the Firebase and TypeScript stack.** Every command, setting and recommendation in the book was checked against these pages in November 2026. The Chapters column shows where the book draws on each one, whether or not the link appears there: "Intro" is the introduction, numbers are Chapters 1 to 12, and letters are Appendices A to E. "Background" means it informed the research but isn't drawn on in the text.

| Start here | What it is |
| --- | --- |
| [Claude Code docs](https://code.claude.com/docs/en/overview) | Install, use and configure Claude Code |
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices) | Tell Claude what it can't see, give it a check to run, enforce the rules that can't bend |
| [Engineering at Anthropic](https://www.anthropic.com/engineering) | In-depth articles on agents, context, tools and evals |
| [Firebase documentation](https://firebase.google.com/docs) | Hosting, Cloud Functions, Firestore, Auth and the emulators |

## Claude Code: the core

| Reference | What it covers | Chapters |
| --- | --- | --- |
| [Overview](https://code.claude.com/docs/en/overview) | What Claude Code is, where it runs, installing it | Intro, 1 |
| [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works) | The agentic loop: gather context, act, verify | 1 |
| [Tools reference](https://code.claude.com/docs/en/tools-reference) | The built-in tools Claude uses | 1 |
| [Best practices](https://code.claude.com/docs/en/best-practices) | What Claude can't see, checks to run, rules to enforce; retired advice | Intro, 1, 2, 3, 4, 5, 9, 10, 11, 12, Appendix A, Appendix D, Appendix E |
| [Common workflows](https://code.claude.com/docs/en/common-workflows) | Everyday recipes, including plan mode and parallel sessions | 2 |
| [Interactive mode](https://code.claude.com/docs/en/interactive-mode) | Keyboard shortcuts and session controls | 1, 2 |
| [Commands](https://code.claude.com/docs/en/commands) | Slash commands such as /clear, /compact, /usage and /model | 1, 2, 3, 10, 12, Appendix E |
| [Goal conditions](https://code.claude.com/docs/en/goal) | /goal: keep a run going until a condition is met | 10, Appendix D, Appendix E |
| [Checkpointing](https://code.claude.com/docs/en/checkpointing) | Rewind, and what checkpoints do and don't cover | 2 |
| [Sessions](https://code.claude.com/docs/en/sessions) | Resuming and continuing sessions | 2 |
| [Memory](https://code.claude.com/docs/en/memory) | CLAUDE.md files, load order and imports | 3, 6, 7, 9, Appendix E |
| [Model configuration](https://code.claude.com/docs/en/model-config) | Choosing models and effort | Intro, 1, 12, Appendix E |
| [Settings](https://code.claude.com/docs/en/settings) | settings.json files, scopes and precedence | 4, 5, 12, Appendix C, Appendix E |
| [Permissions](https://code.claude.com/docs/en/permissions) | Allow, ask and deny rules and their syntax | 4, 5, 7, 8, 9, Appendix C |
| [Permission modes](https://code.claude.com/docs/en/permission-modes) | Auto, Manual, plan, acceptEdits and the other modes | 1, 2, 5, 10, Appendix E |
| [CLI reference](https://code.claude.com/docs/en/cli-reference) | Command-line flags | 1, 2, 9, 10, 12 |
| [Settings JSON schema](https://www.schemastore.org/claude-code-settings.json) | Editor validation for settings.json | Background |

## Claude Code: extending it

| Reference | What it covers | Chapters |
| --- | --- | --- |
| [Hooks](https://code.claude.com/docs/en/hooks) | Hook events, configuration and exit codes | 4, 5, 10, Appendix C |
| [Hooks guide](https://code.claude.com/docs/en/hooks-guide) | Worked hook examples, such as formatting and blocking edits | 4, 5, Appendix E |
| [Subagents](https://code.claude.com/docs/en/sub-agents) | Subagent files in .claude/agents and their frontmatter | 3, 6, 9, 11, 12, Appendix C |
| [Skills](https://code.claude.com/docs/en/skills) | SKILL.md, where Skills live and how they load | 3, 8, 12, Appendix C, Appendix E |
| [MCP](https://code.claude.com/docs/en/mcp) | claude mcp add, scopes and .mcp.json | 3, 8, 11, Appendix E |
| [Plugins](https://code.claude.com/docs/en/plugins/overview) | Packaging and sharing Skills, agents, hooks and MCP servers | 3, 12 |
| [Sandboxing](https://code.claude.com/docs/en/sandboxing) | Filesystem and network isolation for commands | 5, 11, Appendix C |
| [Worktrees](https://code.claude.com/docs/en/worktrees) | Parallel sessions on separate git worktrees | 4, 10, 12 |
| [Security guidance](https://code.claude.com/docs/en/security-guidance) | The security-guidance plugin | 12 |
| [Claude Security](https://code.claude.com/docs/en/claude-security) | Anthropic's security plugin and review tooling | Background |

## Claude Code: automation and teams

| Reference | What it covers | Chapters |
| --- | --- | --- |
| [Headless mode](https://code.claude.com/docs/en/headless) | claude -p, output formats and flags for scripts and CI | 2, 9, 10, 12 |
| [GitHub Actions](https://code.claude.com/docs/en/github-actions) | The Claude GitHub app, /install-github-app and workflow files | 12 |
| [GitHub Actions with cloud providers](https://code.claude.com/docs/en/github-actions-cloud-providers) | Running the action through Google Cloud and other providers | Background |
| [claude-code-action on GitHub](https://github.com/anthropics/claude-code-action) | The official action's source and inputs | 12 |
| [Code review](https://code.claude.com/docs/en/code-review) | The managed Code Review service | 11 |
| [Local code review](https://code.claude.com/docs/en/code-review-local) | /code-review (alias /review) in a session | 6, 10, 11 |
| [Claude Code on Google Cloud](https://code.claude.com/docs/en/google-vertex-ai) | Agent Platform (formerly Vertex AI): environment variables, regions, models | 12 |
| [Managed settings](https://code.claude.com/docs/en/managed-settings) | Organization-wide policy that overrides other scopes | 5, 12 |
| [Costs](https://code.claude.com/docs/en/costs) | Tracking usage and keeping costs down | 1, 12 |
| [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) | Building your own agents on the Claude Code harness | Background |
| [GitLab CI/CD](https://code.claude.com/docs/en/gitlab-ci-cd) | Running Claude Code in GitLab pipelines | Background |

## Anthropic engineering articles and stories

Where the book paraphrases what Anthropic recommends or reports, these are the sources.

| Reference | What it covers | Chapters |
| --- | --- | --- |
| [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Context as a finite budget, and how to spend it | 3 |
| [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Progress files, clean handoffs, end-to-end checks | 3, 4, 10 |
| [Harness design for long-running application development](https://www.anthropic.com/research/harness-design-long-running-apps) | Separating the builder from the grader; harnesses that age | 10, 11, 12 |
| [Writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents) | Tool names, focused tools, useful errors, compact responses | 8 |
| [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/research/building-c-compiler) | Terse, grep-able test output as a signal for agents | 4, 10 |
| [How we contain Claude across products](https://www.anthropic.com/research/how-we-contain-claude) | Sandboxing, and risks from a cloned repo's own configuration | 11 |
| [How we built Claude Code auto mode](https://www.anthropic.com/research/claude-code-auto-mode) | How the auto-mode classifier works and what it misses | 5, 11 |
| [Beyond permission prompts: making Claude Code more secure and autonomous](https://www.anthropic.com/research/claude-code-sandboxing) | Fewer permission prompts with filesystem and network isolation | Background |
| [How Anthropic runs large-scale code migrations with Claude Code](https://claude.com/resources/articles/ai-code-migration) | How Anthropic runs large code migrations with Claude | 9, 10 |
| [LG CNS customer story](https://claude.com/customers/lg-cns) | A modernization program with Claude Code | Background |
| [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Workflows vs. agents, and simple composable patterns | Background |
| [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Defining and measuring "good" | Background |
| [Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) | How Skills load progressively | Background |
| [Code execution with MCP](https://www.anthropic.com/research/code-execution-with-mcp) | Calling MCP tools from code to save context | Background |
| [How Anthropic teams use Claude Code](https://claude.com/resources/articles/how-anthropic-teams-use-claude-code) | How Anthropic's own teams work with Claude Code | Background |
| [Building agents with the Claude Agent SDK](https://claude.com/resources/articles/building-agents-with-the-claude-agent-sdk) | The agent loop behind Claude Code, as an SDK | Background |

## The stack

The official docs behind the Acme Expenses reference architecture and code.

| Reference | What it covers | Chapters |
| --- | --- | --- |
| [Firebase Hosting](https://firebase.google.com/docs/hosting) | Serving the React app | Background |
| [Hosting rewrites to Cloud Functions](https://firebase.google.com/docs/hosting/functions) | Sending /api/\*\* to the API function | Background |
| [Hosting configuration](https://firebase.google.com/docs/hosting/full-config) | firebase.json hosting settings | Background |
| [Get started with Cloud Functions](https://firebase.google.com/docs/functions/get-started) | 2nd gen functions with TypeScript | Intro |
| [Cloud Functions with TypeScript](https://firebase.google.com/docs/functions/typescript) | TypeScript setup for functions | Background |
| [Firestore triggers](https://firebase.google.com/docs/functions/firestore-events) | onDocumentCreated and other document events | 6 |
| [Configure your environment](https://firebase.google.com/docs/functions/config-env) | Parameters, .env files and defineSecret | 5 |
| [Manage functions](https://firebase.google.com/docs/functions/manage-functions) | Runtimes, regions and deploy options | Background |
| [Firestore data model](https://firebase.google.com/docs/firestore/data-model) | Documents, collections and subcollections | 6, 7, 9 |
| [Verify ID tokens](https://firebase.google.com/docs/auth/admin/verify-id-tokens) | Checking Firebase Auth tokens on the server | 8, 11 |
| [Test Security Rules](https://firebase.google.com/docs/rules/unit-tests) | @firebase/rules-unit-testing against the emulator | 4, 6 |
| [Local Emulator Suite](https://firebase.google.com/docs/emulator-suite/install_and_configure) | Installing and running the emulators | Intro, 4, 12 |
| [Connect to the Firestore emulator](https://firebase.google.com/docs/emulator-suite/connect_firestore) | Pointing code and tests at the emulator | 4 |
| [Firebase MCP server](https://firebase.google.com/docs/ai-assistance/mcp-server) | Firebase tools for Claude Code | 3, 5, 11 |
| [Cloud Run: deploy a Node.js service](https://docs.cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-nodejs-service) | The migration path from Functions to Cloud Run | Background |
| [Google Cloud MCP servers](https://docs.cloud.google.com/mcp/supported-products) | Remote MCP endpoints for Google Cloud products | Background |
| [Express error handling](https://expressjs.com/en/guide/error-handling.html) | Express 5 forwarding errors from async handlers | Background |
| [Zod](https://zod.dev) | Schemas shared by the web app and the API | 3, 5, 6, 7, 8 |
| [zod-to-openapi](https://github.com/asteasolutions/zod-to-openapi) | Generating the OpenAPI 3.1 spec from Zod | 8 |
| [openapi-typescript](https://openapi-ts.dev/) | Generating TypeScript types from an OpenAPI spec | 7 |
| [yaml (npm)](https://www.npmjs.com/package/yaml) | Writing and reading openapi.yaml | 8 |
| [Vite](https://vite.dev/guide/) | The React build | Background |
| [Vitest](https://vitest.dev/guide/) | Unit and API tests | 3, 4, 6, 8 |
| [supertest (npm)](https://www.npmjs.com/package/supertest) | HTTP assertions against the Express app | 2, 3, 4, 11 |
| [Playwright](https://playwright.dev/docs/intro) | End-to-end tests | 4, 6, 10 |
| [Playwright web server](https://playwright.dev/docs/test-webserver) | Starting the app and emulators before tests | Background |
| [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk) | The approvals MCP server | 8 |
| [Node.js releases](https://nodejs.org/en/about/previous-releases) | Why the book targets Node 24 LTS | Background |
| [ky](https://github.com/sindresorhus/ky#readme) | HTTP client: timeout, retry, Retry-After and schema validation | 3, 7, 11 |
| [axios-retry](https://github.com/softonic/axios-retry#readme) | The axios alternative and its retry defaults | 7 |
| [openapi-fetch](https://openapi-ts.dev/openapi-fetch/) | Typed clients generated from an OpenAPI spec | Background |
| [TanStack Query](https://tanstack.com/query/latest/docs/framework/react/quick-start) | React server state: caching, retries, invalidation | 3, 6, 7, 11 |
| [TanStack Query testing](https://tanstack.com/query/latest/docs/framework/react/guides/testing) | A fresh QueryClient per test, with retries off | Background |
| [RTK Query](https://redux.js.org/toolkit/rtk-query/overview) | The Redux alternative | Background |
| [Cloud Functions tips](https://firebase.google.com/docs/functions/tips) | Why in-memory state isn't shared between instances | 7 |
| [Firestore quotas](https://firebase.google.com/docs/firestore/quotas) | Document size limits for the rates cache | Background |

## Published since this edition

**Added December 19, 2026.** These pages appeared or changed after the book was checked on November 3, 2026. The December 2026 revision of the manuscript draws on them; the Relevant to column shows where.

| Reference | What it covers | Relevant to |
| --- | --- | --- |
| [Introducing Claude Ship](https://claude.com/resources/articles/introducing-claude-ship) | Agents that review, fix and approve pull requests (November 2026) | 11, 12 |
| [Claude Ship](https://code.claude.com/docs/en/claude-ship) | Code Review, PR Steward and Claude Approvals for team pull requests | 11, 12 |
| [/ship and /steward](https://code.claude.com/docs/en/ship-command) | Open a pull request, review it, and work on feedback and failing checks | 2, 6, 11 |
| [/eval-builder](https://code.claude.com/docs/en/eval-builder) | Test `/code-review` on your past bugs and tune `REVIEW.md` from the results | 11, 12 |
| [Local code review](https://code.claude.com/docs/en/code-review-local) | `/code-review` now hides nits and pre-existing bugs below `max` effort on the newest models; `--include-nits` shows them | 11 |
| [Model configuration: work with Fable](https://code.claude.com/docs/en/model-config#work-with-fable) | Claude Fable 5.2 (November 2026), the tier above Opus, and how to prompt it | 1, 10 |
| [Scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks) | Recurring tasks and `/loop` now run up to 30 days | 12, Appendix E |
| [Set up Claude Code in a large codebase](https://code.claude.com/docs/en/large-codebases) | Nested CLAUDE.md files, sparse worktrees and per-package Skills in monorepos | 3, 12 |
| [Prompt library](https://code.claude.com/docs/en/prompt-library) | Copy-paste prompts by task and role | Appendix B |
| [Set up Claude Code for your organization](https://code.claude.com/docs/en/admin-setup) | Team setup, linked from the best-practices page | 12 |

## Courses

Free courses from [Anthropic Academy](https://anthropic.skilljar.com/) that pair well with this book:

- **Claude Code 101** and **Claude Code in Action**: everyday use, then long sessions with steering, configuration, automation and verification (Chapters 1 to 5, 10)
- **Introduction to subagents** and **Introduction to agent skills** (Chapters 3, 11, 12)
- **Introduction to Model Context Protocol** and **Model Context Protocol: Advanced Topics** (Chapters 3, 8)
- **AI Fluency for Builders** (Introduction, Part 3)
