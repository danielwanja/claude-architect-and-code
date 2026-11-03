# Chapter 6. Build APIs That People and Agents Can Use

*This chapter shows you how to design Acme's partner API as a contract first, then build it with Claude so the code and the contract can't drift apart. You'll add the parts callers depend on: clear errors, pagination, safe retries, versions and auth. Then you'll make the same API easy for AI agents to call, and expose one small tool over MCP.*

A two-person team at a concert-ticketing startup shipped a reseller API in a weekend. Claude wrote most of it, and it worked. Three months later, the support inbox told a different story. One reseller retried a refund call that had timed out and refunded a customer twice. Another got `{"error": "bad"}` back and opened a ticket. A third called `/orders` with no limit, got every order the company had ever sold, and their nightly job timed out. None of these were hard bugs. They were contract gaps: decisions nobody made, so the code made them by accident. The fix was not more code. The team wrote the contract down first, reviewed it like a design, and let tests hold the code to it. Then they noticed something else. Their newest caller wasn't a person. It was a reseller's AI agent, and it read their error messages more literally than any human ever had.

## Write the contract before the code

Acme's accounting partners need two things. They list approved expenses, and they mark each one exported once it reaches their ledger. That's two endpoints, and it's tempting to just ask Claude for them. Don't. Ask for the contract first.

In Acme, the contract is a set of Zod schemas in `packages/shared`. They validate requests in the API, validate forms in the web app, and generate the committed `openapi.yaml` that partners read. Strictly speaking, this is schema-first: Zod is the source of truth and OpenAPI is generated from it. If your team prefers to hand-write `openapi.yaml`, that works too. You'd validate requests with `express-openapi-validator` and generate types with `openapi-typescript`. Pick one source of truth and never edit the other by hand.

Here are the core schemas. Money follows the Acme rule: integer minor units plus a currency code. The partner view of an expense gets its own name, `PartnerExpense`, so it never gets confused with the stored expense the rules work on.

```ts
// packages/shared/src/schemas/partner.ts
import { z } from "../zod.js"; // calls extendZodWithOpenApi(z) once

export const Money = z
  .object({
    amount: z.number().int().nonnegative()
      .openapi({ description: "Integer minor units (cents for USD)" }),
    currency: z.string().length(3)
      .openapi({ description: "ISO 4217 code", example: "EUR" }),
  })
  .openapi("Money");

export const PartnerExpense = z
  .object({
    id: z.string(),
    employeeId: z.string(),
    employeeName: z.string(),
    category: z.string(),
    spentOn: z.string().openapi({ example: "2026-10-14" }),
    original: Money,
    converted: Money.openapi({ description: "USD at submission" }),
    status: z.enum(["approved", "exported"]),
    approvedAt: z.string().openapi({ description: "ISO 8601 time" }),
  })
  .openapi("Expense"); // the name partners see in openapi.yaml
```

The `zod.js` module exists because `@asteasolutions/zod-to-openapi` adds the `.openapi()` method through `extendZodWithOpenApi`, and its README says to call that once, in a shared entry point. Every schema file imports `z` from there.

Next, register each path. The registry describes methods, parameters and every response, including errors.

```ts
// packages/shared/src/openapi/registry.ts (excerpt)
export const registry = new OpenAPIRegistry();

registry.registerPath({
  method: "get",
  path: "/v1/expenses",
  operationId: "listExpenses",
  summary: "List expenses by status, oldest approval first",
  request: { query: ListExpensesQuery },
  responses: {
    200: { description: "One page of expenses",
      content: { "application/json": { schema: ExpensePage } } },
    400: { description: "Invalid query",
      content: { "application/json": { schema: ApiError } } },
    401: { description: "Missing or invalid partner key",
      content: { "application/json": { schema: ApiError } } },
  },
});
```

Chapter 5's `GET /v1/fx/rate` is registered the same way, from `FxRateQuery` and `FxRate`, so the web app's rate preview has a contract too. A small build function turns the registry into a document, and a script writes it to `packages/shared/openapi.yaml`.

```ts
// packages/shared/src/openapi/build.ts
import { OpenApiGeneratorV31 } from "@asteasolutions/zod-to-openapi";
import { registry } from "./registry.js";

export function buildOpenApiDocument() {
  return new OpenApiGeneratorV31(registry.definitions).generateDocument({
    openapi: "3.1.0",
    info: { title: "Acme Expenses API", version: "1.0.0" },
    servers: [{ url: "/api" }],
  });
}
```

The generator returns a plain object, not YAML. The library's README leaves serializing to you, so the script uses the maintained `yaml` package: `stringify(buildOpenApiDocument())` from `yaml`, written to `openapi.yaml`.

Now the workflow. It keeps design and implementation in separate steps.

1. Start in plan mode and ask for the contract only.

   ```text
   # Prompt
   /plan We're adding a partner API: list approved expenses and mark
   one exported. Design the contract only. Add Zod schemas in
   packages/shared and register both paths for OpenAPI. Include error
   responses, cursor pagination and an Idempotency-Key header on the
   POST. Don't write routes yet.
   ```

2. Approve the plan, let Claude write the schemas, and run the generator script it adds to `packages/shared`.
3. Review `openapi.yaml` as a design, not as code. Ask Claude to read it as an outsider would.

   ```text
   # Prompt
   Read packages/shared/openapi.yaml as a partner who has never seen
   our code. List anything ambiguous: units, field names, missing
   error codes, what happens on retry. Don't change any files.
   ```

4. Fix what you agree with, then commit the contract on its own. That commit is the design review your teammates will actually read.
5. Implement the routes in a fresh step, using the "add an API endpoint" Skill from Chapter 3.

When you review the generated spec yourself, check a short list:

- Every amount says its unit, and no field could be read as a float of dollars.
- Every list endpoint has `limit`, `cursor` and a documented maximum.
- Every write says what happens when it's retried.
- Every response a caller can get, including `401`, `404` and `409`, is listed with its body.
- Names are ones a partner would guess, such as `employeeId`, not internal jargon.

The diff of `openapi.yaml` is now the most important file in every API pull request. A one-line schema change shows up there as a visible change to what partners receive.

## Make every response predictable

Partners write code against your responses once, then expect them to hold forever. Three things decide whether they can: errors, pagination and versions.

**One error shape, everywhere.** Every non-2xx response uses the same `ApiError` body: a stable machine-readable `code`, a human `message`, an optional `hint` that says what to do next, and a `requestId` for support. One error handler in the Express app produces it.

```ts
// apps/api/src/errors.ts
import { randomUUID } from "node:crypto";
import type { ErrorRequestHandler } from "express";

export class HttpError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public hint?: string,
  ) { super(message); }
}

export const errorHandler: ErrorRequestHandler = (err, req, res, _n) => {
  const requestId = req.get("x-request-id") ?? randomUUID();
  if (err instanceof HttpError) {
    const { status, code, message, hint } = err;
    res.status(status).json({ error: { code, message, hint, requestId } });
    return;
  }
  console.error({ requestId, err });
  res.status(500).json({ error: { code: "internal",
    message: "Something failed on our side. Retry later.", requestId } });
};
```

Never send stack traces or raw Firestore errors to callers. Log them with the `requestId`, and return the safe message.

**Validate at the edge, with the shared schema.** Routes parse input with the same Zod schema the contract was generated from. A bad query becomes a `400` with a useful hint, not a crash three calls deep.

```ts
// apps/api/src/routes/partner.ts (excerpt)
export const partner = Router();

// Per route, not partner.use(): people's routes share the /api mount.
partner.get("/v1/expenses", requirePartnerKey, async (req, res) => {
  const q = ListExpensesQuery.safeParse(req.query);
  if (!q.success) {
    throw new HttpError(400, "invalid_query", z.prettifyError(q.error),
      "limit must be 1-100; pass nextCursor back as cursor.");
  }
  res.json(await listExpenses(q.data));
});
```

The app mounts this router at `/api`. Behind the Hosting rewrite, the function receives the full original path, such as `/api/v1/expenses`, so that's what callers and supertest use. The spec says the same thing in two parts: a `/api` server and `/v1/...` paths. Call the API through Hosting, port 5000 in the emulator. The function's own URL drops the `/api` prefix, so no route matches.

Express 5 calls `next(err)` for you when a handler's promise rejects, and an `async` handler that throws returns a rejected promise. That's why the route can simply `throw`, and the error middleware still answers.

**Paginate everything that lists.** `ListExpensesQuery` gives `limit` a default of 25 and a maximum of 100. Responses carry `items` and an opaque `nextCursor`, which is `null` on the last page. Order by a stable key, approval time plus document ID, so a partner's incremental sync never skips or repeats a row. Firestore needs a composite index for that query, so ask Claude to add it to `firestore.indexes.json` in the same change.

**Version on purpose.** Everything lives under `/v1`. Inside `v1` you may add optional fields, new endpoints and new error codes. You may not rename, remove, retype or change the meaning of anything. A breaking change means `/v2`, running next to `/v1` until partners move. Put that rule in CLAUDE.md, because it's exactly the kind of judgment Claude can't infer from code:

```markdown
## API versioning
- /v1 changes are additive only. Never rename, remove or retype a
  field, and never change a status code's meaning.
- Breaking changes go in a new /v2 router. Ask before starting one.
```

## Make writes safe to retry, and authorize every caller

Networks fail in the middle. A partner sends "mark exported," the response is lost, and their code retries. Your API must make that retry harmless. That's idempotency.

Acme's export endpoint requires an `Idempotency-Key` header. The first request with a key does the work and stores the response. Any repeat with the same key gets the stored response back, without doing the work again. A repeat with the same key but a different expense gets `422`, because the partner has a bug you should tell them about.

```ts
// apps/api/src/services/export.ts (excerpt)
export async function markExported(p: ExportInput) {
  const db = getFirestore();
  const keyRef = db.doc(`idempotency/${p.partnerId}_${p.key}`);
  const expRef = db.doc(`expenses/${p.expenseId}`);
  return db.runTransaction(async (tx) => {
    const seen = await tx.get(keyRef);
    if (seen.exists) {
      if (seen.get("expenseId") !== p.expenseId) {
        throw new HttpError(422, "idempotency_key_reused",
          "This key was already used for a different expense.",
          "Generate a new key for each expense you export.");
      }
      return seen.get("response") as ExportResult;
    }
    const exp = await tx.get(expRef);
    if (!exp.exists) throw new HttpError(404, "expense_not_found",
      `No expense with id ${p.expenseId}.`);
    if (exp.get("status") !== "approved") {
      throw new HttpError(409, "not_approved",
        `Expense ${p.expenseId} is ${exp.get("status")}.`,
        "Only approved expenses can be exported.");
    }
    const response = { expenseId: p.expenseId, status: "exported" };
    tx.update(expRef, { status: "exported", exportedBy: p.partnerId });
    tx.set(keyRef, { expenseId: p.expenseId, response });
    return response;
  });
}
```

The transaction matters. Without it, two retries arriving together could both see "no key yet" and both run.

Acme has two kinds of callers, so it has two front doors.

- **People** (employees and managers) use the web app. Their requests carry a Firebase ID token, which the `requireAuth` middleware checks with `verifyIdToken`. Remember that the default call doesn't check revocation; pass `true` as the second argument where that matters, such as approvals. Acme wraps that stricter check in a `requireFreshAuth` middleware for its approval routes.
- **Partners** are servers. They send a partner API key in an `X-Api-Key` header. Store only a SHA-256 hash of each key, so a leaked database doesn't leak keys.

```ts
// apps/api/src/middleware/partner-key.ts (excerpt)
export const requirePartnerKey: RequestHandler = async (req, res, n) => {
  const key = req.get("x-api-key");
  if (!key) throw new HttpError(401, "missing_api_key",
    "Send your partner key in the X-Api-Key header.");
  const hash = createHash("sha256").update(key).digest("hex");
  const snap = await getFirestore().doc(`partnerKeys/${hash}`).get();
  if (!snap.exists || snap.get("revoked") === true) {
    throw new HttpError(401, "invalid_api_key",
      "This key is unknown or revoked.", "Ask Acme for a new key.");
  }
  res.locals.partnerId = snap.get("partnerId") as string;
  n();
};
```

The Admin SDK bypasses Security Rules, so `firestore.rules` must deny all client access to `partnerKeys` and `idempotency`. Authentication says who is calling. Authorization says what they may touch. Partners may list and export, nothing else. Managers may see only the approvals routed to them. Check both on every request, in the server, never in the client.

## Let contract tests keep code and spec honest

A contract that nobody checks is a wish. Two kinds of contract tests keep Acme's honest, and both run in the normal test commands.

The first test fails when someone changes a schema but forgets to regenerate `openapi.yaml`. It runs in `npm test`, with no emulator.

```ts
// packages/shared/test/openapi.contract.test.ts
import { readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { parse } from "yaml";
import { buildOpenApiDocument } from "../src/openapi/build.js";

test("committed openapi.yaml matches the Zod schemas", () => {
  const file = new URL("../openapi.yaml", import.meta.url);
  const committed = parse(readFileSync(file, "utf8"));
  expect(committed).toEqual(buildOpenApiDocument());
});
```

The second kind checks that real responses match the contract. These supertest tests hit the Express app against a seeded Firestore emulator, so they run in `npm run test:emu`. They parse every body, success or error, with the shared schema.

```ts
// apps/api/test/partner.contract.test.ts (excerpt)
test("list returns a valid ExpensePage", async () => {
  const res = await request(app).get("/api/v1/expenses?limit=2")
    .set("X-Api-Key", TEST_PARTNER_KEY).expect(200);
  const page = ExpensePage.parse(res.body);
  expect(page.items).toHaveLength(2);
  expect(page.nextCursor).not.toBeNull();
});

test("a bad limit returns the documented error", async () => {
  const res = await request(app).get("/api/v1/expenses?limit=500")
    .set("X-Api-Key", TEST_PARTNER_KEY).expect(400);
  expect(ApiError.parse(res.body).error.code).toBe("invalid_query");
});
```

If you want the server itself to refuse off-contract traffic, add `express-openapi-validator` with `validateRequests` and `validateResponses` turned on. Its README says body parsers must come before validated routes and that you must register an error handler. Many teams enable response validation only in tests, where a mismatch should fail loudly.

The CLAUDE.md rule "every API change updates openapi.yaml and its contract tests" now has teeth. If Claude forgets either half, a test fails, and Claude sees it before you do.

The same spec gives partners a typed client in their own repo:

```bash
npx openapi-typescript openapi.yaml -o src/acme-api.d.ts
```

The generated `paths` and `components` types pair with [openapi-fetch](https://openapi-ts.dev/openapi-fetch/) for typed calls, and `openapi-react-query` wraps those in TanStack Query hooks. Generated types are compile-time only, so a careful partner still validates responses. Acme's own web app skips this step. It imports the Zod schemas from `@acme/shared`, which check at runtime too. One caveat from the stack research: `openapi-typescript` declares a peer dependency on TypeScript 5, so expect a peer warning on newer TypeScript. Any OpenAPI viewer can render the same file as reference docs.

## Design for callers that read your docs literally

An AI agent calling your API has no intuition. It has your names, your descriptions, your responses and your errors. That's all. Anthropic's article on [writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents) describes a tool as a contract between deterministic software and a non-deterministic caller. An API endpoint that agents call is exactly that kind of contract.

The article's advice maps cleanly onto API design:

| Guidance for agent tools | What it means for Acme's API |
| ----------------- | ----------------------- |
| Build task-shaped tools, not thin wrappers | Offer "pending approvals for me," not three calls to join |
| Return meaningful context | Include `employeeName` and readable amounts, not only IDs |
| Offer concise and detailed responses | Support `view=summary` and `view=full` |
| Paginate, filter and truncate | Default small pages; always return `nextCursor` |
| Write actionable errors | Use `hint` to say what to send next |
| Describe inputs as you would to a new hire | Name it `employeeId`, not `user`; state units |

Two details from the article are worth knowing. In its tests, concise responses used about a third of the tokens of detailed ones. And Claude Code caps a tool response at 25,000 tokens by default, so an endpoint that returns everything will simply be cut off.

Descriptions matter more than you'd expect. The article describes Claude adding the current year to search queries until the team fixed the tool's description. Your `summary` and `description` fields in the registry are prompts. Write them with the same care.

For Acme, the agent-shaped endpoint is `GET /api/v1/approvals/pending`. It uses the manager's ID token and returns only expenses waiting for that manager. The summary view has five fields per item: `expenseId`, `employeeName`, `amountDisplay`, `category` and `ageDays`. The full view adds dates, the converted amount and the employee's note. The web app's Pending approvals screen reads the same endpoint, through its `usePendingApprovals` hook.

Then test it the way the article suggests: give an agent realistic tasks with answers you can check, read the transcripts, and improve what confused it.

```text
# Prompt
Using only GET /api/v1/approvals/pending against the emulator, answer:
"Which of my pending approvals are over $300, oldest first?"
Afterwards, list every point where our descriptions, field names or
errors slowed you down. Suggest exact wording changes in registry.ts.
```

Run a handful of tasks like that, keep a few aside as a check, and let Claude refactor the descriptions. Then rerun the held-out tasks to confirm it helped.

## Expose one small tool over MCP

Managers at Acme want to ask Claude "what's waiting for me?" without opening the app. MCP, introduced in Chapter 3, lets you offer that as a tool. Resist the urge to expose the whole API. Expose one read-only tool that does one job.

Here is the tool's contract. Write it down before any code, exactly as you did for the REST API.

```text
Tool: approvals_list_pending
Description: List expenses waiting for the signed-in manager's
  approval. Read-only. It cannot approve or reject anything.
Inputs:
  limit    integer 1-50, default 10
  cursor   string from a previous call's nextCursor
  view     "summary" (default) or "full" (adds dates and notes)
Returns: items, nextCursor, totalPending
Errors: not_signed_in (no token set); otherwise the API's own
  error, such as invalid_token or cursor_invalid (retry without it)
```

The server is a thin adapter. It calls `GET /api/v1/approvals/pending` with the manager's own token and reshapes nothing it doesn't have to. All rules stay in the API and in `packages/shared`. With the official MCP TypeScript SDK (`@modelcontextprotocol/sdk`), a local stdio version fits on one screen:

```ts
// tools/approvals-mcp/server.ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from
  "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const api = process.env.ACME_API_URL ?? "http://127.0.0.1:5000/api";
const server = new McpServer({ name: "acme-approvals", version: "1.0.0" });

server.registerTool("approvals_list_pending", {
  description: "List expenses waiting for the signed-in manager's " +
    "approval. Read-only. It cannot approve or reject anything.",
  inputSchema: {
    limit: z.number().int().min(1).max(50).default(10),
    cursor: z.string().optional(),
    view: z.enum(["summary", "full"]).default("summary"),
  },
  annotations: { readOnlyHint: true },
}, async ({ limit, cursor, view }) => {
  if (!process.env.ACME_TOKEN) {
    const text = JSON.stringify({ error: { code: "not_signed_in",
      message: "No manager token.",
      hint: "Set ACME_TOKEN to your Acme ID token." } });
    return { content: [{ type: "text", text }], isError: true };
  }
  const q = new URLSearchParams({ limit: String(limit), view });
  if (cursor) q.set("cursor", cursor);
  const res = await fetch(`${api}/v1/approvals/pending?${q}`, {
    headers: { Authorization: `Bearer ${process.env.ACME_TOKEN}` },
  });
  // Pass the API's body through: the page, or ApiError with its hint.
  const text = await res.text();
  return { content: [{ type: "text", text }], isError: !res.ok };
});

await server.connect(new StdioServerTransport());
```

The SDK validates the inputs against the Zod shape before your handler runs, and the description is the one from the contract, word for word. The server answers `not_signed_in` itself when no token is set. Otherwise it passes the API's error through, so a bad token arrives as the API's `missing_token` or `invalid_token`. Node.js 24 runs this file directly, because it uses no TypeScript-only syntax. Add `tools/*` to the root `workspaces` list, so the server gets its own dependencies.

A manager connects it to Claude Code at user scope, because it's tied to their own identity. For a local server, the options come before the name, and the command comes after `--`:

```bash
claude mcp add --env ACME_TOKEN="$ACME_TOKEN" --scope user \
  --transport stdio acme-approvals \
  -- node ~/acme-expenses/tools/approvals-mcp/server.ts
```

Once you host it remotely over HTTP with OAuth, `/mcp` handles the sign-in and no token sits in your configuration. In settings, allow just this one tool:

```json
{
  "permissions": {
    "allow": ["mcp__acme-approvals__approvals_list_pending"]
  }
}
```

Three safety rules apply. First, authorize every hop: the MCP server forwards the manager's identity, and the API checks it. Never give the server a shared key that can see everyone's approvals. Second, keep approving out of the tool for now; a human clicks Approve. Third, remember that expense notes are written by employees. They flow into the agent's context, which makes them a prompt-injection path. The Claude Code docs warn that servers returning external content carry this risk. Chapter 11 covers the defenses. The [Claude Code MCP docs](https://code.claude.com/docs/en/mcp) cover scopes, OAuth and output limits.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Design the contract in plan mode and commit it before any route. | Let the first implementation decide what the API means. |
| Keep one source of truth and generate everything else from it. | Hand-edit `openapi.yaml` when Zod is the source. |
| Return one error shape with a stable code and a useful hint. | Send stack traces or `{"error": "bad"}` to callers. |
| Require an idempotency key on writes that partners retry. | Assume a timed-out request never reached the server. |
| Make `/v1` changes additive and put the rule in CLAUDE.md. | Rename a field because the new name reads better. |
| Write descriptions and errors an agent can act on. | Expose your whole API as MCP tools because you can. |
| Authorize every request in the server, for people, partners and agents. | Trust the client, or an MCP server's shared key, to filter data. |

## Try it on Acme Expenses

1. Generate `openapi.yaml`, then run the "read it as a partner" review prompt. Fix two findings, regenerate, and confirm `npm test` passes the drift test. Then change one schema without regenerating and watch it fail.
2. Add contract tests for the export endpoint: the same key twice gives one export and the same response, and the same key for a different expense gives `422 idempotency_key_reused`. Run them with `npm run test:emu`.
3. Add `view=summary` and `view=full` to `GET /api/v1/approvals/pending`. Seed twenty pending expenses and compare the response sizes.
4. Write five realistic manager questions with known answers. Have Claude answer them using only the pending-approvals endpoint, then apply its suggested description changes and rerun two questions you held back.

## Remember

> **Write the contract first, then make the code prove it matches.**
>
> - Errors, pagination, retries and versions are design decisions, not polish.
> - Agents read your descriptions literally, so write them for a new hire.
> - Expose the smallest tool that does the job, and authorize every call.
>
> *From The Principles:* Define "good" before you build; Grant the least capability, and authorize every hop.
