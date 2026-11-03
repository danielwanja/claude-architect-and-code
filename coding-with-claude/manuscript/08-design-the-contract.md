# Chapter 8. Design the Contract, Then Let Claude Build to It

*Design an API as a contract first, have Claude build to it, and make drift impossible to miss, for human and AI callers alike.*

**You'll set up:** a generated, committed contract, a drift test, a versioning rule in `CLAUDE.md`, one run of the add-endpoint Skill, and one read-only MCP tool.

A two-person team at a concert-ticketing startup shipped a reseller API in a weekend. Claude wrote most of it, and it worked. Three months later, the support inbox disagreed. One reseller retried a timed-out refund and refunded a customer twice, another got `{"error": "bad"}` back, and a third called `/orders` with no limit and got every order ever sold.

None of these were hard bugs. They were decisions nobody made, so the code made them by accident. The team started writing the contract first, and then noticed their newest caller wasn't a person: a reseller's AI agent, reading their error messages more literally than any human had.

## When to use this playbook

Use it for any endpoint someone else will call: another team, a partner, a mobile app on its own release schedule, or an AI agent. They can't read your code. The contract is all they get, and every gap in it becomes their bug.

Skip it for a private route that only your own UI calls, shipped in the same pull request. There the shared types are the contract, and Chapter 6's slice playbook is enough.

## The moves at a glance

1. Pick one source of truth, and generate the rest.
2. Design the contract in plan mode, and commit it before any route.
3. Review it as an outsider would.
4. Build each endpoint with a Skill, and let a drift test hold the line.
5. Test it with an agent, and expose only the smallest tool.

## Pick one source of truth, and generate the rest

A contract lives in two places: the types your code validates against and the spec callers read. Write both by hand and they drift.

- **Schema-first.** Acme's Zod schemas in `packages/shared` validate requests and forms, and generate the committed `openapi.yaml`.
- **Spec-first.** A hand-written `openapi.yaml` generates the types and the request validation.

Either works; editing both doesn't. Claude can't tell which file is the source, so say so as a Gotcha in `CLAUDE.md`:

```markdown
## Gotchas
- packages/shared/openapi.yaml is generated from Zod. Don't hand-edit.
```

That line is advice. The check is a drift test: it rebuilds the spec and fails when it differs from the committed file. It runs in `npm test`:

```ts
// packages/shared/test/openapi.contract.test.ts (excerpt)
test("committed openapi.yaml matches the Zod schemas", () => {
  const file = new URL("../openapi.yaml", import.meta.url);
  const committed = parse(readFileSync(file, "utf8"));
  expect(committed).toEqual(buildOpenApiDocument());
});
```

If Claude touches this test, check that the expected side is still a freshly built document. A second kind of contract test parses every real response with the shared schema (`apps/api/test/partner.contract.test.ts` at tag `ch08`).

**In your repo:** name your contract's source of truth in a one-line Gotcha, and ask Claude for a test that fails when the other copy drifts.

## Design the contract in plan mode, before any route

Fix the contract before any code depends on it. Start in plan mode (Chapter 2).

### Step 1. Ask for the contract only

Use it when you start an endpoint that others will call:

```text
# Prompt
/plan We're adding a partner API: list approved expenses and mark
one exported. Design the contract only. Add Zod schemas in
packages/shared and register both paths for OpenAPI. Include error
responses, cursor pagination and an Idempotency-Key header on the
POST. Don't write routes yet.
```

Approve the plan, let Claude write the schemas, and run the generator it adds.

### Step 2. Review the spec as an outsider

Read `openapi.yaml` as a design, not as code, and in a fresh context (Chapter 11). Use it when the spec exists and nothing calls it yet:

```text
# Prompt
Read packages/shared/openapi.yaml as a partner who has never seen
our code. List anything ambiguous: units, field names, missing
error codes, what happens on retry. Don't change any files.
```

### Step 3. Check the decisions callers depend on

These decisions turn into support tickets when nobody makes them. Ask Claude to show you each one in the spec, with its line:

- **Units on every amount.** Integer cents plus a currency code, never a float of dollars.
- **Bounded lists.** `limit`, `cursor` and a documented maximum, ordered by a stable key so a sync never skips or repeats a row.
- **One error shape.** A stable `code`, a `message`, a `hint` that says what to do next, and a `requestId`. No stack traces.
- **Safe retries.** What every write does when it arrives twice.
- **Every status code.** Each response a caller can get, `401` and `409` included, with its body.
- **Guessable names.** `employeeId`, not `user`.

Retries need a word more. A partner sends "mark exported," the response is lost, and their code retries. An idempotent write makes that harmless: the first request with an `Idempotency-Key` does the work and stores the response, and a repeat gets the stored response back. A reused key with a different expense gets `422`.

### Step 4. Commit the contract on its own

Fix what you agree with, regenerate, and commit the contract with no routes. That commit is the design review your teammates will actually read. From then on, the `openapi.yaml` diff is the most important file in every API pull request.

**In your repo:** before the next endpoint another team will call, put its contract in a pull request of its own and ask that team to review it.

## Build to the contract with a Skill, and write down the judgment calls

With the contract committed, building is routine, and a routine procedure is a Skill (Chapter 3). Acme's `add-endpoint` Skill walks the same steps every time. Run it once per endpoint:

```text
/add-endpoint GET /v1/expenses (partner list, committed contract)
/add-endpoint POST /v1/expenses/{id}/export (idempotent)
```

Write the tests first and lock them (Chapter 4). Use it when the contract and its tests are committed:

```text
# Prompt
Implement GET /v1/expenses to the committed contract in
packages/shared/openapi.yaml. The contract tests are locked: don't
edit them or the spec. Make npm run test:emu pass and paste the
output. If the contract itself looks wrong, stop and tell me why.
```

Some decisions can't be read from code. Versioning is the classic one, so it goes in `CLAUDE.md`:

```markdown
## API versioning
- /v1 changes are additive only. Never rename, remove or retype a
  field, and never change a status code's meaning.
- Breaking changes go in a new /v2 router. Ask before starting one.
```

Rules for the API alone, such as "check auth in every route" and "use the shared error shape," go in a path-scoped rules file, which loads only when Claude touches matching files (Chapter 3).

Then let the checks hold the line:

- **In the normal commands.** The drift test runs in `npm test` and the contract tests in `npm run test:emu`, so CI runs both.
- **Before Claude can finish.** A `Stop` hook keeps Claude working until the check passes (Chapter 4). Point it at the fast suite.
- **In the server.** Authentication says who is calling; authorization says what they may touch. Check both in every route. The UI explains; the server enforces (Chapter 6).

**In your repo:** write your API's versioning rule as two lines in `CLAUDE.md`, and check that your contract tests run in the command CI already runs.

## Make the API easy for agents to call

An AI agent calling your API has no intuition. It reads your names, descriptions and errors literally. Anthropic's article on [writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents) calls a tool a contract between deterministic software and a non-deterministic caller. Its advice maps onto API design:

| Guidance for agent tools | What it means for Acme's API |
| --- | --- |
| Task-shaped, not thin wrappers | "Pending approvals for me," not three calls to join |
| Return meaningful context | `employeeName` and a readable amount, not only IDs |
| Concise and detailed responses | `view=summary` and `view=full` |
| Paginate, filter and truncate | Small default pages; always a `nextCursor` |
| Actionable errors | A `hint` that says what to send next |

Descriptions are prompts. The article tells how Claude kept adding the year to its search queries until one tool description was fixed. Write every `description` for a new hire who takes each word literally.

Acme's agent-shaped endpoint is `GET /api/v1/approvals/pending`: the manager's own token, only what waits for that manager, a five-field summary view or a full view.

### Test it with an agent

Give an agent realistic tasks with checkable answers, and fix what confused it. Use it when an endpoint is meant for agents or another team:

```text
# Prompt
Using only GET /api/v1/approvals/pending against the emulator, answer:
"Which of my pending approvals are over $300, oldest first?"
Afterwards, list every point where our descriptions, field names or
errors slowed you down. Suggest exact wording changes in registry.ts.
```

Write five tasks like that and hold two back. Let Claude apply its changes, then rerun the two. Keep the changes only if those got easier.

**In your repo:** run the agent-test prompt against one endpoint others call, and apply one description fix.

## Expose the smallest MCP tool, and authorize every hop

Acme's managers want to ask Claude "what's waiting for me?" MCP lets you offer that as a tool (Chapter 3 connects the MCP servers). Don't expose the whole API. Expose one read-only tool, and write its contract first:

```text
Tool: approvals_list_pending
Description: List expenses waiting for the signed-in manager's
  approval. Read-only. It cannot approve or reject anything.
Inputs:
  limit    integer 1-50, default 10
  cursor   string from a previous call's nextCursor
  view     "summary" (default) or "full" (adds dates and notes)
Returns: items, nextCursor, totalPending
Errors: not_signed_in (no token); otherwise the API's own error
```

Use it when the tool contract is written and the endpoint behind it exists:

```text
# Prompt
Build tools/approvals-mcp: one stdio MCP server with the tool
contract above, using the official MCP TypeScript SDK. Make it a thin
adapter over GET /api/v1/approvals/pending: forward the manager's
token, pass the API's body through, add no rules of its own.
Read-only. Write the tests first, then the server.
```

The finished server fits on one screen: `tools/approvals-mcp/server.ts` at tag `ch08`.

Each manager adds it at user scope, because it runs with their own identity. Options go before the name; the command goes after `--`:

```bash
claude mcp add --env ACME_TOKEN="$ACME_TOKEN" --scope user \
  --transport stdio acme-approvals \
  -- node ~/acme-expenses/tools/approvals-mcp/server.ts
```

A server hosted over HTTP with OAuth signs in through `/mcp` instead, so no token sits in your configuration. Allow just this one tool:

```json
{
  "permissions": {
    "allow": ["mcp__acme-approvals__approvals_list_pending"]
  }
}
```

Three safety rules apply:

1. **Authorize every hop.** The server forwards the manager's identity, and the API checks it. Never give it a shared key that sees everyone's approvals.
2. **Keep writes out of the tool for now.** A human clicks Approve.
3. **Treat employee-written fields as untrusted input.** Expense notes reach the agent's context, so they're a prompt-injection path (Chapter 11).

The [Claude Code MCP docs](https://code.claude.com/docs/en/mcp) cover scopes, OAuth and output limits.

**In your repo:** list every tool you expose to agents, drop any that write, and check that each call carries the user's identity.

## Checklist for your repo

- [ ] For an API others call, commit the contract before any route, and add a test that fails when code and contract drift.
- [ ] Turn repeatable procedures into Skills; add `disable-model-invocation: true` to side-effect Skills so only you can start them.
- [ ] Prefer a CLI to an MCP server; commit only servers you trust; disable the rest in `/mcp`.
- [ ] Check for files outside scope, invented APIs, swallowed errors, duplicated logic and new dependencies.

## Try it

1. **On your own repo:** pick one endpoint another team calls. Ask Claude to read its contract (or its route and tests) as an outsider and list everything ambiguous: units, names, error codes, retries.
2. **On Acme Expenses:** change one schema without regenerating `openapi.yaml`, and watch the drift test fail.
3. **On Acme Expenses:** run the agent test with five manager questions, holding two back; apply the description changes and rerun the two.

## Remember

> **Write the contract first, then make the code prove it matches.**
>
> - Errors, pagination, retries and versions are design decisions, not polish.
> - Agents read your descriptions literally, so write them for a new hire.
> - Expose the smallest tool that does the job, and authorize every call.
>
> *From The Principles:* Define "good" before you build; Grant the least capability, and authorize every hop.

