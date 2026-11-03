# Appendices

These appendices collect the reusable pieces from the book in one place. Copy them, then change them to fit your repo. They use the Acme Expenses names, paths and commands throughout, so replace those first.

## Appendix A. Prompt Recipes

Each recipe is a starting point, not a script. Name the real files, state the constraints, and say what "done" means. Most recipes work best in plan mode, so you can approve the approach before any edit. Press `Shift+Tab` until the status bar shows plan mode, or put `/plan` before the prompt.

### Explore before you change anything

Use it on day one, or before any change in unfamiliar code.

```text
# Prompt
Read apps/api/src/routes/expenses.ts and the tests next to it.
Don't change anything yet. Tell me how approval is decided today,
which functions in packages/shared/src/rules it calls, and which
tests cover it. List anything that surprised you.
```

### Plan a change

Use it for anything you can't describe as a one-sentence diff.

```text
# Prompt
Plan this change: expenses over $75 need a receipt before submission.
Don't edit files. List every file you'd touch and why, the tests you'd
add first, and the order of the steps. Call out any open questions.
```

### Inventory a legacy app

Use it before a migration (Chapter 4).

```text
# Prompt
Map the legacy app in legacy/ into migration/map.md. For each
screen, list its route, the PHP endpoints it calls, the MySQL tables
it reads or writes, and every business rule you find in the code.
Mark each rule with the file and line where it lives. Don't fix anything.
```

### Pin legacy behavior with characterization tests

Use it before you convert a screen.

```text
# Prompt
Write characterization tests for the legacy "submit expense" endpoint.
Record what it returns today for these inputs: a USD expense, a EUR
expense, a zero amount, and a missing category. Assert current behavior,
even where it looks wrong, and flag the odd cases in a comment.
```

### Build a typed client from a provider's spec

Use it when you integrate an external API (Chapter 5).

```text
# Prompt
Using only docs/fx-api/openapi.yaml and the house libraries in
CLAUDE.md, write apps/api/src/services/fx-client.ts. Put timeouts and
retries on one ky instance; write no retry loop. Validate with
.json(Schema). Cache in Firestore: in Cloud Functions a Map isn't one.
If the spec doesn't define something you need, stop and ask.
```

### Implement an endpoint from the spec

Use it after the API design is reviewed (Chapter 6).

```text
# Prompt
/add-endpoint GET /v1/expenses/{id}/history
Return the status changes for one expense, newest first, paginated.
Follow packages/shared/openapi.yaml exactly once you've updated it.
```

### Drive a change with tests

A test-driven change in two prompts (Chapter 7). First, the failing tests:

```text
# Prompt
Write Vitest tests for a new rule in packages/shared/src/rules: an
expense over $2,500 needs Finance approval after the manager approves.
Use a table of cases, including exactly $2,500 and $2,500.01.
Run them and show me that they fail. Don't write the implementation.
```

Review and commit the tests, and lock them with a deny rule. Then implement:

```text
# Prompt
Implement the rule so the tests you just wrote pass. Don't edit any
test file. Run npm test and npm run typecheck and show the output.
If a test looks wrong, stop and tell me instead of changing it.
```

### Test a Security Rule

Use it whenever `firestore.rules` changes.

```text
# Prompt
Add tests in tests/rules for the expenses collection with
@firebase/rules-unit-testing. Cover: an employee reads their own
expense, an employee can't read a colleague's, a manager reads their
reports' expenses, and an anonymous user reads nothing. Use assertFails
for every denied case. Run them with npm run test:emu.
```

### Write an end-to-end test

Use it for a user flow that crosses every layer.

```text
# Prompt
Write a Playwright test in apps/web/e2e for this flow: an employee
submits a $120 expense, their manager approves it, and the employee
sees "Approved". Use the emulators and seeded users. Wait on visible
UI state, never on fixed timeouts. Run it with npm run test:e2e.
```

### Plan a whole slice

Use it with the template in Appendix C (Chapter 8).

```text
# Prompt
Read docs/slices/bulk-approve.md. Plan the slice bottom-up: data,
Security Rules, shared rule, API route, client, UI, tests, docs.
For each layer, name the files and the tests that prove it works.
Flag anything in the spec that is ambiguous before you plan further.
```

### Interview me for a spec

Use it when the idea is still fuzzy. Anthropic's best-practices guide suggests letting Claude interview you, writing the spec, and implementing it in a fresh session.

```text
# Prompt
I want managers to bulk-approve expenses. Interview me, one question
at a time, until you can fill in every section of the slice template
in docs/slices/TEMPLATE.md. Then write docs/slices/bulk-approve.md.
Don't plan or write code yet.
```

### Find every place a rule is assumed

Use it before you change a business rule (Chapter 9).

```text
# Prompt
Find every place that assumes a single approval per expense: code,
Security Rules, tests, fixtures, emails, exports, docs and openapi.yaml.
Report each as file:line with one sentence on what it assumes.
Don't change anything.
```

### Review a branch in a fresh session

Use it in a new session, never the one that wrote the code (Chapter 11).

```text
# Prompt
Review this branch against main. Don't edit anything. Check it against
CLAUDE.md and docs/pre-merge-checklist.md. For each finding give the
file, line, evidence and severity: blocker, should-fix or nit.
List every test whose expected value changed and explain why.
```

### Write the pull request description

Use it when the slice is done and verified.

```text
# Prompt
Write the PR description for this branch. Start with the user outcome
in one sentence. Then list what changed per layer, how you verified it
(commands and results), what is out of scope, and what a reviewer
should look at first. Keep it under 300 words.
```

### Turn a repeated correction into a rule

Use it when you have corrected Claude twice on the same point.

```text
# Prompt
Twice today you used parseFloat on an amount. Propose one line for
CLAUDE.md that would have prevented it, and say whether a hook or a
lint rule would enforce it better. Don't edit any file yet.
```

### Hand off a long session

Use it before `/clear`, or when you stop for the day.

```text
# Prompt
Write docs/progress/bulk-approve.md for whoever continues this work.
Include the goal, what is done and verified, what is in progress, the
next three steps, decisions we made and why, and the commands to run.
```

### Start a whole-pie run from a brief

Use it as the first turn of a long run, in a fresh worktree, after you've written the brief from Appendix E (Chapter 10). Set the `/goal` only after you've read the answer.

```text
# Prompt
Read docs/briefs/finance-dashboard.md and every design it lists.
Don't write code yet. Write docs/briefs/finance-dashboard.features.json
with one entry per behavior, all "passes": false. Then give me your
plan in ten lines and every assumption the brief doesn't settle.
Stop there and wait for me.
```

## Appendix B. Templates

Four files make up Acme's shared Claude Code setup. All four are committed, reviewed like code, and read by every session on the team. Change the paths and commands to match your repo before you copy them. Keep each one short; every line in `CLAUDE.md` and every Skill description costs context.

### Project CLAUDE.md

This is the full version of the canonical file from Chapter 3. Add Chapter 6's "API versioning" section between the rules and the house libraries, where the repo's copy has it. API-only rules, such as keeping `app.ts` free of `firebase-functions` imports, stay in `.claude/rules/api.md`. Keep yours under 200 lines. For each line, ask two questions: could Claude find this by reading the code, and would it actually go and look? If both answers are yes, leave it out. That's why there's no description of the architecture or the folders. The "House libraries" section is there for the opposite reason: Claude can see which packages are installed, but not that you never want a hand-written retry loop or cache.

```markdown
# Acme Expenses

## Commands
- npm run dev        # web + api against the Firebase emulators
- npm test           # unit tests (Vitest), all workspaces
- npm run test:emu   # API + rules tests inside the emulators
- npm run test:e2e   # Playwright end-to-end tests
- npm run typecheck
- npm run lint

## Rules
- Money is integer cents + currency code. Never floats.
- Business rules live in packages/shared/src/rules. UI and API import
  them; never re-implement a rule in a component or a route.
- Every API change updates openapi.yaml and its contract tests.
- Run typecheck and the affected tests before you say a task is done.
- Every /v1 route uses requireAuth (requireFreshAuth for approvals,
  requirePartnerKey for partner routes) and validates input with Zod.
- Routes start at /v1; app.ts mounts them at /api. Callers use /api/v1.
- The server and Security Rules enforce rules. The UI only explains.
- Status: draft -> submitted -> [awaiting_finance ->] approved |
  rejected -> exported. Up to $75 (amountBase) is auto-approved at
  submit; over $2,500 needs Finance after the manager.
- Never read, print or log secrets. The FX key comes from defineSecret.

## House libraries
- HTTP: ky. Configure timeout and retry on the instance; never write
  retry loops, backoff or Retry-After handling by hand.
- React server state: TanStack Query. No fetching in useEffect.
  Query keys come from the factories in apps/web/src/queries.
- Validate every response with the @acme/shared Zod schema
  (ky's .json(Schema)).
- Ask before adding a dependency that overlaps one of these.
```

The file continues with the gotchas, the workflow and the compaction notes:

```markdown
## Gotchas
- packages/shared/openapi.yaml is generated from Zod. Don't hand-edit.
- Emulator suites share ports and the demo-acme project: one at a time.

## Workflow
- Explore and plan before any change that touches several files.
- Keep diffs small: one user outcome per branch.
- Never change a test's expected value without saying why.
- New or changed routes: use the add-endpoint Skill.
- Commit messages: imperative mood, one logical change per commit.

## Compact Instructions
- Keep the current plan, files changed, and failing test names.
- Drop full test logs once the failure is fixed.
```

The "run typecheck and the affected tests" line is a request, and it works most of the time. The `Stop` hook described after the settings file enforces the unit-test half of it.

### Project settings with permissions and a hook

Commit this as `.claude/settings.json`. Settings files are strict JSON, so no comments or trailing commas.

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": [
      "Bash(npm test *)",
      "Bash(npm run typecheck)",
      "Bash(npm run lint)",
      "Bash(npm run test:emu)",
      "Bash(npm run test:e2e)",
      "Bash(git status *)", "Bash(git diff *)",
      "Bash(git log *)", "Bash(git commit *)"
    ],
    "ask": ["Bash(git push *)", "Bash(npm install *)"],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./apps/api/.secret.local)",
      "Bash(firebase deploy *)",
      "mcp__firebase__firebase_deploy"
    ]
  },
  "hooks": {
    "PreToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{
        "type": "command",
        "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/protect-files.sh"
      }]
    }]
  },
  "sandbox": { "enabled": true, "failIfUnavailable": true }
}
```

The last deny rule blocks the Firebase MCP server's `firebase_deploy` tool. If you named the server something other than `firebase` in `.mcp.json`, change the middle part of the rule to match. The hook script goes in `.claude/hooks/protect-files.sh`. Make it executable with `chmod +x`:

```bash
#!/bin/bash
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')
FILE_PATH="${FILE_PATH//\\//}"
PROTECTED_PATTERNS=(".env" ".secret.local" "package-lock.json" ".git/")
for pattern in "${PROTECTED_PATTERNS[@]}"; do
  if [[ "$FILE_PATH" == *"$pattern"* ]]; then
    echo "Blocked: $FILE_PATH matches protected pattern '$pattern'" >&2
    exit 2
  fi
done
exit 0
```

Exit code 2 blocks the edit and sends the message to Claude. The script needs `jq` installed on every developer's machine.

To enforce "tests pass before done," add Chapter 7's `tests-green.sh` as a `Stop` hook. It goes beside `PreToolUse` in the same `hooks` object, with the same handler shape and no `matcher`. Chapter 7 shows the full entry.

Read the file from top to bottom as three decisions. The allow list covers the inner loop: tests, typecheck, lint and local commits, so Claude never stops to ask about them. The ask list covers anything that leaves the machine or brings in new code. The deny list covers secrets and deploys. Claude Code checks deny first, and no other settings file can allow what this one denies. The hook and the sandbox do the enforcing, because deny rules on Bash and Read are not a security boundary on their own. Personal additions, such as a temporary deny rule on test files during a test-driven change, go in `.claude/settings.local.json` instead.

### Reviewer subagent

Commit this as `.claude/agents/acme-reviewer.md`. It has no Edit or Write tools. Bash is there so it can run git and the tests; for a strictly read-only reviewer, remove Bash and paste the diff into your request.

```markdown
---
name: acme-reviewer
description: Read-only reviewer for Acme diffs. Use proactively before a PR.
tools: Read, Grep, Glob, Bash
model: opus
---
You review changes to Acme Expenses. You never edit files.
Use Bash only for git diff, git log, git show, npm test,
npm run typecheck and npm run lint.

Review the current branch against main. Check:
- Scope: files changed that the task didn't need
- Rules imported from packages/shared/src/rules, never copied
- Money in integer cents with a currency code; no floats
- Every /v1 route uses requireAuth (requireFreshAuth for approvals,
  requirePartnerKey for partners) and validates input with Zod
- openapi.yaml and contract tests updated with any API change
- Tests: changed expected values, deleted assertions, .skip
- Errors: catch blocks that hide failures or return defaults
- firestore.rules: anything looser than before
- Secrets: keys or tokens in code, tests, fixtures or logs

Report each finding as: severity (blocker, should-fix, nit),
file:line, evidence, suggested fix. If there are no blockers,
say so. Don't invent issues to fill the list.
```

Ask for it by name ("Use the acme-reviewer subagent to review this branch") or let Claude delegate to it.

### The add-endpoint Skill

This is the Skill from Chapter 3. Commit it as `.claude/skills/add-endpoint/SKILL.md`. Run it with `/add-endpoint GET /v1/expenses/{id}/history`, or let Claude pick it up when you ask for a new route. Claude Code puts the text after the Skill name where `$ARGUMENTS` appears.

```markdown
---
name: add-endpoint
description: Add or change an Acme /v1 API endpoint, schema to tests.
---
# Add an API endpoint

Endpoint: $ARGUMENTS

1. Read apps/api/src/routes/expenses.ts and its tests to match
   the existing patterns.
2. Define request and response Zod schemas in packages/shared.
   Export the types from there.
3. Register the path with the OpenAPI generator in packages/shared.
   Regenerate openapi.yaml and commit it.
4. Add the route in apps/api/src/routes. Validate input with the
   shared schema. Call rules from packages/shared/src/rules.
5. Return errors in the same shape the existing routes use.
6. Add supertest cases in apps/api/test: success, invalid input,
   missing token, and a user who isn't allowed.
7. Run npm run typecheck and npm run test:emu. Paste the output.
```

Two optional changes are worth considering once the Skill works. To make it test-first, move step 6 before step 4 and add "run them and confirm they fail." To keep Claude from picking it up on its own, add `disable-model-invocation: true` to the frontmatter; then only a person can start it.

## Appendix C. Slice Spec Template

Write one spec per slice, before the first prompt. Save it as `docs/slices/<name>.md` and point Claude at it in plan mode. A good spec fits on one screen. If yours doesn't, the slice is probably two slices.

```markdown
# Slice: <short name>

## Outcome
One sentence from the user's point of view.
Example: A manager can approve up to 20 submitted expenses at once.

## Acceptance criteria
- Given <state>, when <action>, then <result>.
- Include the edge cases: limits, empty input, wrong role, errors.

## Layers touched
- [ ] Firestore data model
- [ ] firestore.rules
- [ ] packages/shared (schemas, rules)
- [ ] apps/api (routes, services, triggers)
- [ ] apps/web (client, UI)
- [ ] openapi.yaml and docs

## Data changes
New or changed fields and collections, and any backfill. Or "None".

## Rule changes
The rule added or changed, as plain if/then sentences. Or "None".

## API changes
Method, path, request and response shapes, error codes,
pagination, idempotency. Or "None".

## UI states
Empty, loading, success, partial success, validation error,
server error, not allowed. One line each on what the user sees.

## Tests
- Unit (Vitest): rule cases, including boundaries
- API (supertest, npm run test:emu): success and each error code
- Security Rules (tests/rules): allowed and denied cases
- End to end (Playwright, npm run test:e2e): the main flow

## Out of scope
What this slice will not do, so nobody builds it by accident.
```

Use it in four steps:

1. Write the spec yourself, or have Claude interview you and draft it. Either way, you own the final text.
2. Commit the spec on the branch before any code, so the reviewer can compare the diff with it.
3. In plan mode, ask Claude to plan the slice from the spec (the "Plan a whole slice" recipe in Appendix A).
4. When the slice is done, tick off each acceptance criterion in the pull request description, with the test that proves it.

Fill in "Out of scope" with care. It is the section that stops Claude, and you, from gold-plating. When a reviewer asks "what about X?", the answer should already be there.

## Appendix D. Pre-Merge Checklist

Run through this before you approve any pull request, whoever wrote it. Save a copy as `docs/pre-merge-checklist.md` so reviewer sessions and subagents can read it.

### Scope

- [ ] The pull request delivers one user outcome, as described in its slice spec.
- [ ] Every changed file is needed for that outcome.
- [ ] The diff is small enough to review properly in under an hour.

### Correctness

- [ ] Business rules are imported from `packages/shared/src/rules`, not re-implemented.
- [ ] Money is integer cents plus a currency code everywhere it is touched.
- [ ] Every library call and external endpoint exists in its docs or saved spec.
- [ ] No `catch` block hides a failure or returns a made-up default.

### Tests

- [ ] New behavior has tests at the right layer: unit, API, rules or end to end.
- [ ] No existing expected value changed without a stated reason.
- [ ] No tests were deleted, skipped or weakened to make the suite pass.
- [ ] `npm run typecheck`, `npm run lint`, `npm test` and `npm run test:emu` pass.
- [ ] `npm run test:e2e` passes for flows this change touches.

### API and security

- [ ] API changes are reflected in `openapi.yaml` and its contract tests.
- [ ] Every new `/v1` route uses `requireAuth` (`requireFreshAuth` for approvals, `requirePartnerKey` for partners) and validates input with Zod.
- [ ] `firestore.rules` is no looser than before, or a specialist approved the change.
- [ ] No secrets, tokens or `.env` values appear in code, tests, fixtures or logs.
- [ ] New dependencies were discussed and are actually used.

### Merge

- [ ] A fresh session or the reviewer subagent reviewed the change, and a human read its findings.
- [ ] The pull request description says how the change was verified.
- [ ] A named human approves and merges.

Treat an unchecked box as a question, not a failure. Sometimes the answer is "this change doesn't need an end-to-end test," and that is fine if the reviewer agrees. What matters is that someone asked. When the same box keeps catching problems, move the check left: into `CLAUDE.md`, into the reviewer subagent, or into a hook.

## Appendix E. Whole-Pie Brief Template

Write one brief per long run, before the first prompt. Save it as `docs/briefs/<name>.md` on the run's branch, so the builder and the reviewer read the same file. Each section answers one of the questions Anthropic's best-practices guide asks before a run goes unattended (Chapter 10).

```markdown
# Brief: <short name>

## End state
What done looks like, concretely. Point at the oracle:
"matches docs/designs/<name>/*.png" or "passes every case in
tests/parity". List each screen, route or behavior in one line.

## Validation
The exact checks, as commands and comparisons:
- npm run typecheck, lint, test, test:emu and test:e2e exit 0.
- One Playwright spec per design; screenshot and list differences.
- Totals or parity cases that must match the oracle exactly.

## Scope limits
Out: what this run must not build, even with time to spare.

## Guardrails
- Files and folders it must not edit (shared rules, locked tests).
- Dependencies it must not add.
- Invariants that must hold (integer cents, server-side checks).

## Cap
Stop after <N> turns. Hard limits: --max-turns and --max-budget-usd
with -p, plus your account's spend limit.

## Sign-off
Never push, deploy or touch main. Finish with
docs/briefs/<name>.report.md: what you built, what you assumed,
what differs from the oracle. <Name> reviews and lands it as slices.
```

Then set the goal in one message. Write it as evidence Claude must show, because the evaluator reads only the conversation:

```text
/goal docs/briefs/<name>.md is built: every entry in
docs/briefs/<name>.features.json is "passes": true, shown by
printing the file; every Validation command exits 0 with output
shown; no guardrail file changed; or stop after <N> turns
```

Use it in four steps:

1. Write the brief yourself, or have Claude interview you and draft it. Ask a fresh session to list the questions it leaves open, and fix them.
2. Start the run in its own worktree. Send the "Start a whole-pie run from a brief" recipe from Appendix A, and read the plan and assumptions before you go on.
3. Set the goal, and keep the Stop hook from Chapter 7 in place as the deterministic check.
4. Grade the result with a fresh reviewer and the oracle, then land it as slices with specs from Appendix C.
