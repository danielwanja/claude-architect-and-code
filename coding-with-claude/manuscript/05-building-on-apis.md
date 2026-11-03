# Chapter 5. Build on Other People's APIs

*This chapter shows you how to integrate a third-party API with Claude Code so the result matches the real service, not Claude's memory of services like it. You will give Acme a typed, tested exchange-rate client with timeouts, retries, caching, a properly stored secret, and error states users can understand.*

A developer at a travel startup asked Claude to integrate a hotel availability API. Claude wrote a clean client in about ten minutes. It also wrote a mock of the API and a full set of tests. Everything passed.

In staging, every call failed. The real API wrapped its results in a `data` field. Its date parameter was `check_in`, not `checkin`. Claude had written the client from a general sense of how hotel APIs tend to look. Then it wrote a mock that agreed with the client. The tests proved only that the code agreed with itself.

The provider's docs existed. They just weren't in the repo, so they weren't in the session. This chapter closes that gap. When you build on someone else's API, the provider's contract is the only truth. Claude needs it in front of it, and your tests need to check against reality, not a mock Claude invented.

## Give Claude the real contract, not its memory

Acme converts foreign-currency expenses to USD when an employee submits them. The rate and its date are stored with the expense. The rates come from an external exchange-rate service, which this book calls "the rates provider." Its base URL is `https://api.rates.example/v2/`.

Claude knows a lot about exchange-rate APIs in general. That is the danger. General knowledge produces plausible endpoints, parameters and response shapes. Plausible is not correct.

So the first step is to put the provider's contract in the repo:

- **The spec.** If the provider publishes an OpenAPI document, download it and commit it as `docs/fx-api/openapi.yaml`. Record the version and the date you fetched it at the top.
- **The notes.** Specs rarely capture everything. Rate limits, retry advice, weekend behavior and key rotation often live in prose docs. Save the parts you rely on into `docs/fx-api/notes.md`, with links back to the source pages.

If the provider has no spec, ask Claude to draft a minimal one for just the operations you use, from the docs you saved. Then check every line against the docs yourself. A small, verified spec beats a large, guessed one.

Claude can fetch docs pages with its web tool. Allow only the provider's docs domain, for example `WebFetch(domain:docs.rates.example)`, and treat fetched pages as untrusted input (Chapter 11). Save what you need into the repo, so every session sees the same contract.

Here is the part of the provider's spec that Acme uses:

```yaml
# docs/fx-api/openapi.yaml (excerpt)
# Source: provider spec v2.4, fetched 2026-10-28
openapi: 3.1.0
info: { title: Rates provider (excerpt used by Acme), version: "2.4" }
servers:
  - url: https://api.rates.example/v2
security:
  - apiKey: []
paths:
  /rates/{date}:
    get:
      operationId: getRatesForDate
      parameters:
        - { name: date, in: path, required: true,
            schema: { type: string, format: date } }
        - { name: base, in: query, required: true,
            schema: { type: string } }
      responses:
        "200":
          description: Daily rates for the base currency
          content:
            application/json:
              schema: { $ref: "#/components/schemas/RatesResponse" }
        "429": { description: Rate limited. See Retry-After. }
components:
  securitySchemes:
    apiKey: { type: apiKey, in: header, name: X-Api-Key }
  schemas:
    RatesResponse:
      type: object
      required: [base, date, rates]
      properties:
        base: { type: string }
        date: { type: string, format: date }
        rates: { type: object, additionalProperties: { type: number } }
```

Keep the `openapi` and `info` header even in an excerpt. Without it, the file isn't a valid OpenAPI document, and the type generator in the next section can't read it. The `securitySchemes` entry records how the key is sent.

Before any code exists, ask Claude to read the contract back to you. This catches gaps in your saved docs while they are cheap to fix.

```text
# Prompt
The rates provider's spec is docs/fx-api/openapi.yaml. Its notes
on limits and errors are in docs/fx-api/notes.md. Read both.
Don't write code yet. Tell me the operation we need for "rates
for a base currency on a date", its parameters, its error
responses, the rate limit, and what it returns for a weekend date.
Cite the spec path or notes section for each answer. If something
isn't in these files, say so instead of guessing.
```

Acme's answer surfaced one detail that matters later. For a weekend date, the provider returns the previous business day's rates, and the `date` field in the response says which day that was.

Make the contract rule stick with a path-scoped rules file, `.claude/rules/fx-api.md` (Chapter 3 introduced these). It loads whenever Claude touches the client or its tests:

```markdown
---
paths:
  - "apps/api/src/services/fx-*.ts"
  - "apps/api/test/**"
---

# Rates provider rules

- The contract is docs/fx-api/openapi.yaml. Call only operations
  defined there. If you need another one, stop and ask.
- Validate every response with the schemas in fx-schemas.ts.
- Fixtures in apps/api/test/fixtures/rates-provider/ are recorded
  from the provider's sandbox. Never hand-edit or invent one.
```

## Turn the spec into types, and check every response at the boundary

A spec in the repo helps Claude read. Generated types help the compiler check. `openapi-typescript` turns an OpenAPI 3.0 or 3.1 document into TypeScript types:

```bash
npx openapi-typescript docs/fx-api/openapi.yaml \
  -o apps/api/src/services/fx-api.d.ts
```

The output exports `paths` and `components`. Commit it, and regenerate it whenever you update the spec. Check the package's TypeScript peer range against your own version when you install it. The [openapi-typescript docs](https://openapi-ts.dev/) cover the options.

Types disappear at runtime, though. They describe what the provider promised, not what it sent. A provider can rename a field, return a string instead of a number, or send an HTML error page with a 200 status. So you also validate every response at the boundary, with a Zod schema:

```ts
// apps/api/src/services/fx-schemas.ts
import { z } from "zod";
import type { components } from "./fx-api";

const Currency = z.string().regex(/^[A-Z]{3}$/);

export const RatesResponse = z.object({
  base: Currency,
  date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
  rates: z.record(Currency, z.number().positive()),
});
export type Rates = z.infer<typeof RatesResponse>;

// Breaks npm run typecheck if the schema and the spec drift apart.
type Spec = components["schemas"]["RatesResponse"];
type Assert<T extends true> = T;
export type RatesMatchSpec = Assert<Rates extends Spec ? true : false>;
```

The last three lines are a trick worth stealing. If the spec changes and the Zod schema no longer fits it, `npm run typecheck` fails. The compiler, not a reviewer's memory, keeps the two in sync. The schema is also stricter than the spec where it matters: three-letter currency codes and positive rates, the facts your money math depends on.

## Wrap the provider in a thin client that expects failure

Every provider call goes through one module, `apps/api/src/services/fx-client.ts`. Routes never call the provider directly. That gives you one place for timeouts, retries, caching and error mapping, and one place to change when the provider changes.

Ask for the client with its failure behavior spelled out. If you leave it out, Claude will write the happy path well and the unhappy paths vaguely.

```text
# Prompt
Write apps/api/src/services/fx-client.ts, following
.claude/rules/fx-api.md. Use getRatesForDate only.
- 3-second timeout per attempt; at most 3 attempts.
- Retry only on network errors, 429 and 5xx, with exponential
  backoff. On 429, honor Retry-After, capped at 5 seconds.
- Never retry other 4xx responses.
- Validate with RatesResponse; throw FxError with a code.
- Cache successful results per date and base; never cache failures.
- Read config lazily so tests can inject fetch.
Show me the code before you write tests.
```

The first part holds the configuration and a typed error. Tests can inject a fake `fetch` and turn off the retry delay.

```ts
// apps/api/src/services/fx-client.ts (part 1)
import type { paths } from "./fx-api";
import { RatesResponse, type Rates } from "./fx-schemas";

export type FxErrorCode =
  | "timeout" | "rate_limited" | "unavailable" | "rejected"
  | "bad_response";

export class FxError extends Error {
  readonly code: FxErrorCode;
  constructor(code: FxErrorCode, message: string) {
    super(message);
    this.code = code;
  }
}

type FxConfig = {
  baseUrl: () => string; // "https://api.rates.example/v2/"
  apiKey: () => string;
  fetch?: typeof fetch; // tests pass a fake
  retryDelayMs?: number; // tests pass 0
};

let config: FxConfig | undefined;
const cache = new Map<string, Promise<Rates>>();

export function configureFx(c: FxConfig): void {
  config = c;
  cache.clear();
}
```

The second part is the retry loop. A rates lookup is a read, so retrying it is safe. Don't copy this loop onto calls that create or change something on the provider's side. Those need idempotency, which Chapter 6 covers.

```ts
// apps/api/src/services/fx-client.ts (part 2)
const MAX_ATTEMPTS = 3;
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function getJson(url: URL, c: FxConfig): Promise<unknown> {
  for (let attempt = 1; ; attempt++) {
    const backoff = (c.retryDelayMs ?? 250) * 2 ** attempt;
    let res: Response;
    try {
      res = await (c.fetch ?? fetch)(url, {
        headers: { "X-Api-Key": c.apiKey() },
        signal: AbortSignal.timeout(3_000),
      });
    } catch (err) {
      const timedOut = err instanceof Error && err.name === "TimeoutError";
      if (attempt >= MAX_ATTEMPTS) {
        throw new FxError(timedOut ? "timeout" : "unavailable", String(err));
      }
      await sleep(backoff);
      continue;
    }
    if (res.ok) {
      // An HTML error page with a 200 is a bad response, not a crash.
      return res.json().catch(() => {
        throw new FxError("bad_response", "rates provider: body is not JSON");
      });
    }
    const retryable = res.status === 429 || res.status >= 500;
    if (!retryable || attempt >= MAX_ATTEMPTS) {
      const code = res.status === 429 ? "rate_limited"
        : res.status >= 500 ? "unavailable" : "rejected";
      throw new FxError(code, `rates provider: HTTP ${res.status}`);
    }
    const wait = Number(res.headers.get("retry-after")) * 1000;
    await sleep(wait > 0 ? Math.min(wait, 5_000) : backoff);
  }
}
```

Look at the `res.ok` branch. A plain `return res.json()` would reject with a `SyntaxError` on that HTML page, and nothing downstream catches a `SyntaxError`, so the user would get a 500. Mapping it to `bad_response` keeps every provider failure inside `FxError`.

Do the worst-case arithmetic. Three three-second attempts plus the waits finish in about twenty seconds, well inside Firebase Hosting's 60-second request timeout for the `/api/**` rewrite. Change the timeout or attempt count, and redo the sum.

The third part is the public function, with the cache:

```ts
// apps/api/src/services/fx-client.ts (part 3)
// Only a path that exists in the provider's spec type-checks here.
const RATES_PATH: keyof paths = "/rates/{date}";

export function getRates(date: string, base: string): Promise<Rates> {
  const key = `${date}:${base}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const pending = fetchRates(date, base);
  cache.set(key, pending);
  pending.catch(() => cache.delete(key)); // never cache a failure
  return pending;
}

async function fetchRates(date: string, base: string): Promise<Rates> {
  if (!config) throw new Error("configureFx() was not called");
  const path = RATES_PATH.replace("{date}", date).slice(1);
  const url = new URL(path, config.baseUrl());
  url.searchParams.set("base", base);
  const parsed = RatesResponse.safeParse(await getJson(url, config));
  if (!parsed.success) {
    throw new FxError("bad_response", parsed.error.message);
  }
  return parsed.data;
}
```

Look at `RATES_PATH`. Its type is the set of paths in the generated spec types. If Claude, or you, writes `"/rate/{date}"` or `"/latest"`, the typecheck fails. That is the cheapest possible defense against an invented endpoint.

The cache stores the promise, so ten simultaneous submissions for the same day cause one provider call. Each function instance keeps its own copy in memory, which is enough to stay well under the rate limit. If you later need a shared cache, store rates in Firestore keyed by date and base.

The submit route uses the client and the shared conversion rule. It never does its own currency math.

```ts
// apps/api/src/routes/expenses.ts (excerpt): submit
// USD expenses skip conversion; this is the foreign-currency path.
const today = new Date().toISOString().slice(0, 10);
const fx = await getRates(today, expense.currency);
const rate = fx.rates["USD"];
if (rate === undefined) {
  throw new FxError("bad_response", `no USD rate for ${fx.base}`);
}
await ref.update({
  status: "submitted",
  amountBase: convertToUsd(expense, rate).amount, // shared rule
  baseCurrency: "USD",
  fxRate: rate,
  fxRateDate: fx.date, // the provider's date, not the one we asked for
});
```

`convertToUsd` lives in `packages/shared/src/rules/money.ts`. It takes the amount in integer minor units with its currency code, plus the rate, and returns integer USD cents with one documented rounding rule (Chapter 7 pins it with tests). The route stores `fx.date`, not `today`. On a Saturday, that records Friday's date, which is what the provider actually used.

## Keep the API key in Secret Manager, never in a prompt

The rates provider needs an API key. In production it lives in Cloud Secret Manager, declared with `defineSecret` and bound to the `api` function. The base URL isn't secret, so it is a plain string parameter.

```ts
// apps/api/src/index.ts (excerpt)
import { onRequest } from "firebase-functions/https";
import { defineSecret, defineString } from "firebase-functions/params";
import { app } from "./app";
import { configureFx } from "./services/fx-client";
// ...initializeApp, setGlobalOptions, triggers

const fxApiKey = defineSecret("FX_API_KEY");
const fxBaseUrl = defineString("FX_BASE_URL");

configureFx({
  baseUrl: () => fxBaseUrl.value(),
  apiKey: () => {
    const key = fxApiKey.value(); // read at request time, not load
    if (!key) throw new Error("FX_API_KEY is not set");
    return key;
  },
});

export const api = onRequest({ secrets: [fxApiKey] }, app);
```

This keeps `app.ts` free of `firebase-functions` imports, and the secret is read only when a request needs it. The Firebase docs say a secret is available only to functions that bind it, and advise checking for an empty value, as the getter does.

Set the production value from your own terminal:

```bash
firebase functions:secrets:set FX_API_KEY
```

For local work, `FX_BASE_URL` goes in `apps/api/.env`, and a sandbox key goes in `apps/api/.secret.local`, which the Functions emulator reads. Git-ignore `.secret.local`. The [Firebase configuration docs](https://firebase.google.com/docs/functions/config-env) explain the file order and the emulator-only overrides.

Now keep the key away from Claude. The key has no reason to be in the conversation. Sessions are saved to disk as transcripts, and anything in context can end up in a log, a commit or a fixture. Deny reads of the secrets file in the shared `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(./apps/api/.secret.local)"],
    "allow": ["WebFetch(domain:docs.rates.example)"]
  }
}
```

A `Read` deny also blocks edits to that path. It does not stop a script Claude runs from opening the file, so it's a guardrail, not a wall. The sandbox is the real boundary, and Chapter 11 covers it. The [permissions docs](https://code.claude.com/docs/en/permissions) explain the rule syntax.

A few habits finish the job:

- Never paste a key into a prompt, even "just to debug." Give Claude the error message and the status code instead.
- Use a separate sandbox key for development and CI. Rotate it if it ever shows up somewhere it shouldn't.
- When you need fresh fixtures, have Claude write the recording script, and then run it yourself with the key in your shell environment.

## Test against recorded reality, and let a contract test fail loudly

In the opening story, the mock came from the same misunderstanding as the client. Build your test doubles from real responses instead.

**Record fixtures from the sandbox.** Run your recording script against the provider's sandbox for a handful of cases: a weekday, a weekend, an unknown currency, a bad key. Save the raw responses under `apps/api/test/fixtures/rates-provider/`, with the date you recorded them. Your rules file says Claude must never invent or hand-edit one.

**Unit-test the client with a fake fetch that replays fixtures.** Inject the fake through `configureFx`. Don't mock the module under test.

```ts
// apps/api/test/fx-client.test.ts (excerpt)
import { readFileSync } from "node:fs";
import { expect, test } from "vitest";
import { configureFx, getRates } from "../src/services/fx-client";

const weekday = readFileSync(
  new URL("./fixtures/rates-provider/eur-weekday.json", import.meta.url),
  "utf8",
);

function useFake(...responses: Response[]): string[] {
  const calls: string[] = [];
  configureFx({
    baseUrl: () => "https://api.rates.example/v2/",
    apiKey: () => "test-key",
    retryDelayMs: 0,
    fetch: async (url) => {
      calls.push(String(url));
      return responses.shift() ?? new Response(null, { status: 500 });
    },
  });
  return calls;
}

test("retries one 503, then parses the recorded response", async () => {
  const calls = useFake(new Response(null, { status: 503 }),
    new Response(weekday, { status: 200 }));
  const fx = await getRates("2026-10-30", "EUR");
  expect(fx.rates["USD"]).toBeGreaterThan(0);
  expect(calls).toHaveLength(2);
});
```

Then ask Claude for the rest of the cases as a list you can review before it writes them. A 400 is not retried. A 429 waits for `Retry-After`. A response missing `rates` throws `bad_response`, and so does a 200 with an HTML body. Two calls for the same day hit the provider once. A failed call is not cached. Add one more test that parses every fixture file with `RatesResponse`, so fixtures and schema can't drift apart. Chapter 7 goes deeper into reviewing test lists like this one.

**Add a contract test against the live sandbox.** Unit tests prove your code handles the responses you recorded. They can't tell you the provider changed last night. A contract test can. It calls the real sandbox and validates the response with the same schema.

```ts
// apps/api/test/contract/rates-provider.contract.test.ts
import { expect, test } from "vitest";
import { configureFx, getRates } from "../../src/services/fx-client";

const live = process.env.FX_CONTRACT === "1";

test.skipIf(!live)("rates provider still honors our contract", async () => {
  configureFx({
    baseUrl: () => process.env.FX_BASE_URL ?? "",
    apiKey: () => process.env.FX_SANDBOX_KEY ?? "",
  });
  const day = new Date(Date.now() - 86_400_000).toISOString();
  const fx = await getRates(day.slice(0, 10), "EUR");
  expect(fx.base).toBe("EUR");
  expect(fx.rates["USD"]).toBeGreaterThan(0);
});
```

Normal `npm test` runs skip it, so everyday tests never touch the network. Run it on a schedule in CI with `FX_CONTRACT=1` and the sandbox key from your CI secret store (Chapter 12). Zod drops unknown fields by default, so a new field still passes. A renamed, removed or retyped field fails, and the Zod error names it. That is the loud failure you want, before your users notice.

## Show the failure to the user, and make Claude prove every call

Someday the provider will be down when someone clicks Submit. Decide now what happens, and write it down. Don't let Claude pick a behavior quietly in the middle of a coding task.

Acme's product decision is simple. If no rate is available, the submit fails, and the expense stays a draft. Nothing is converted with a guessed or stale rate. The API turns every `FxError` into one documented error, using the `HttpError` class and error handler in `apps/api/src/errors.ts`. They're part of the starter repo, and Chapter 6 walks through them:

```ts
// apps/api/src/app.ts (excerpt)
import type { ErrorRequestHandler } from "express";
import { HttpError, errorHandler } from "./errors";
import { FxError } from "./services/fx-client";

const fxErrors: ErrorRequestHandler = (err, _req, _res, next) => {
  if (!(err instanceof FxError)) return next(err);
  console.error("rates provider failed", err.code, err.message);
  next(new HttpError(err.code === "rejected" ? 502 : 503,
    "fx_unavailable", "Exchange rate unavailable.",
    "Your draft is saved. Try submitting again in a few minutes."));
};
app.use(fxErrors); // must come before Chapter 6's errorHandler
app.use(errorHandler);
```

The internal code (`timeout`, `rejected` and so on) goes to the logs. A `rejected` usually means a bad or expired key, so alert on it. The user gets one stable code, and the web app turns it into words:

```tsx
// apps/web/src/screens/expense-edit/SubmitError.tsx
const MESSAGES: Record<string, string> = {
  fx_unavailable:
    "We couldn't get today's exchange rate. Your draft is saved. " +
    "Try submitting again in a few minutes.",
};

export function SubmitError({ code }: { code: string }) {
  return (
    <p role="alert">
      {MESSAGES[code] ?? "Something went wrong. Your draft is saved."}
    </p>
  );
}
```

Cover the other states too. While the submit is in flight, say the app is getting today's rate. After success, show the converted amount with its rate and date, such as "$54.21 at 1.0842 (rate of Oct 30)." People trust a number more when they can see where it came from.

Finally, before the pull request merges, make Claude prove the integration matches the contract. Do it in a fresh session, so the reviewer isn't biased toward code it just wrote:

```text
# Prompt
List every HTTP call to the rates provider in apps/api/src. For
each one, give the file and line, the URL path, query parameters
and headers, and the operation in docs/fx-api/openapi.yaml that
it matches. Flag any call, parameter or response field with no
match in the spec. Don't fix anything.
```

A short, boring answer is the goal. When something turns up, fix it and add a test.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Commit the provider's spec and notes to the repo before you write code. | Let Claude build an integration from what it remembers about similar APIs. |
| Validate every response with a schema where it enters your system. | Trust generated types to check data at runtime. |
| Retry only safe reads, with backoff, a timeout and a cap on attempts. | Retry every failure in a tight loop until the provider rate-limits you. |
| Keep keys in Secret Manager and deny Claude read access to local secret files. | Paste an API key into a prompt, a test or a fixture. |
| Build test doubles from responses recorded from the real sandbox. | Test the client against a mock that Claude wrote from the same guess. |
| Run a scheduled contract test that fails loudly when the provider changes. | Find out the provider changed when a user's submit fails. |
| Decide the failure behavior with your product owner and show it clearly in the UI. | Let Claude quietly fall back to a stale or guessed rate. |

## Try it on Acme Expenses

1. Save the rates provider's spec excerpt from this chapter as `docs/fx-api/openapi.yaml`. Generate types with `openapi-typescript`. Then change `RATES_PATH` to `"/latest"` and confirm that `npm run typecheck` fails.
2. Ask Claude to propose the full test list for `fx-client.ts` before writing any tests. Compare it with the cases in this chapter, add what's missing, then have Claude write and run them with `npm test`.
3. Edit a copy of a fixture so `rates` is a string instead of an object. Confirm that the fixture test fails, the client throws `bad_response`, and the Zod error names the field.
4. Point `FX_BASE_URL` in `apps/api/.env` at an address that doesn't respond, start the app with `npm run dev`, and submit a EUR expense. Check that the request gives up in under twenty seconds and the draft is still there, and that the UI shows the `fx_unavailable` message.

## Remember

> **Build on the provider's real contract, check every response against it, and plan for the day it fails.**
>
> - Put the spec in the repo; never let Claude guess an endpoint.
> - Validate at the boundary; retry only safe reads, with limits.
> - Test against recorded reality, and run a live contract test.
>
> *From The Principles:* Send each question where its answer lives; Verify it or contain it.
