# Chapter 5. Build on Other People's APIs

*This chapter shows you how to integrate a third-party API with Claude Code so the result matches the real service, not Claude's memory of services like it. You'll have Claude research a library before it codes, record the choice where every session sees it, test the configuration, and enforce it in review.*

A developer at a travel startup asked Claude to integrate a hotel availability API. Claude wrote a clean client in about ten minutes. It also wrote a mock of the API and a full set of tests. Everything passed.

In staging, every call failed. The real API wrapped its results in a `data` field. Its date parameter was `check_in`, not `checkin`. Claude had written the client from a general sense of how hotel APIs tend to look. Then it wrote a mock that agreed with the client. The tests proved only that the code agreed with itself.

The provider's docs existed. They just weren't in the repo, so they weren't in the session. This chapter closes that gap. When you build on someone else's API, the provider's contract is the only truth. Claude needs that contract in front of it, and your tests need to check against reality, not a mock Claude invented.

## Give Claude the real contract, not its memory

Acme converts foreign-currency expenses to USD when an employee submits them. The rate and its date are stored with the expense. The rates come from an external exchange-rate service, which this book calls "the rates provider." Its base URL is `https://api.rates.example/v2/`.

Claude knows a lot about exchange-rate APIs in general. That is the danger: general knowledge produces plausible endpoints, and plausible is not correct. So put the provider's contract in the repo:

- **The spec.** If the provider publishes an OpenAPI document, download it and commit it as `docs/fx-api/openapi.yaml`. Record the version and the date you fetched it at the top.
- **The notes.** Rate limits, retry advice, weekend behavior and key rotation often live in prose docs. Save the parts you rely on into `docs/fx-api/notes.md`, with links to the source pages.

No spec? Have Claude draft a minimal one for the operations you use, from the saved docs, and check every line yourself. A small, verified spec beats a large, guessed one. If Claude fetches docs pages, allow only the provider's docs domain, such as `WebFetch(domain:docs.rates.example)`, and treat the pages as untrusted input (Chapter 11).

Here is the part of the provider's spec that Acme uses:

```yaml
# docs/fx-api/openapi.yaml (excerpt)
# Source: provider spec v2.4, fetched 2026-10-28
openapi: 3.1.0
info: { title: Rates provider (excerpt used by Acme), version: "2.4" }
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

Keep the `openapi` and `info` header even in an excerpt, or the type generator in the next section can't read the file.

Before any code exists, ask Claude to read the contract back to you. It catches gaps in your saved docs while they're cheap to fix.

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

Acme's answer surfaced one detail that matters later: for a weekend date, the provider returns the previous business day's rates, and the response's `date` says which day.

Make the contract stick with a path-scoped rules file, `.claude/rules/fx-api.md` (Chapter 3 introduced these). It loads whenever Claude touches the client or its tests. The middle rules come from decisions later in this chapter:

```markdown
---
paths:
  - "apps/api/src/services/fx-*.ts"
  - "apps/api/test/**"
---

# Rates provider rules

- The contract is docs/fx-api/openapi.yaml. Call only operations
  defined there. If you need another one, stop and ask.
- Call the provider only through the ky instance in fx-client.ts.
  Configure retries there; never hand-roll a loop or a backoff.
- Validate every response with the schemas in fx-schemas.ts, and
  map every provider failure to FxError in toFxError.
- Cloud Functions memory is per instance and lost on cold starts.
  A Map may dedupe calls in flight; it is never a cache. Cache
  rates in Firestore, through fx-rates.ts.
- Fixtures in apps/api/test/fixtures/rates-provider/ are recorded
  from the provider's sandbox. Never hand-edit or invent one.
```

## Turn the spec into types, and check every response at the boundary

A spec in the repo helps Claude read. Generated types help the compiler check. `openapi-typescript` turns an OpenAPI 3.0 or 3.1 document into TypeScript types:

```bash
npx openapi-typescript docs/fx-api/openapi.yaml \
  -o apps/api/src/services/fx-api.d.ts
```

The output exports `paths` and `components`. Commit it, and regenerate it whenever you update the spec. The [openapi-typescript docs](https://openapi-ts.dev/) cover the options.

Types disappear at runtime, though. They describe what the provider promised, not what it sent. So you also validate every response at the boundary, with a Zod schema:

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

The last three lines are a trick worth stealing. If the spec changes and the schema no longer fits it, `npm run typecheck` fails, so the compiler keeps the two in sync. The schema is also stricter than the spec where your money math depends on it: three-letter codes and positive rates.

## Let a library handle the plumbing, and hand-write only your rules

Every provider call needs timeouts, retries, backoff and `Retry-After` handling. That's plumbing, and it's easy to get subtly wrong: a backoff with no cap, a `Retry-After` sent as a date, a timeout that's never retried. Well-maintained libraries have already fixed those bugs. What no library knows is your rules: which failures deserve another try, what the user sees, and what may be cached. Hand-write only those.

Left alone, Claude often writes the plumbing too. Ask for "a client with retries" and you may get a hand-rolled loop and a `Map` used as a cache, because so much example code looks like that. The fix is a process, not a cleverer prompt.

### Ask Claude to research the choice before it codes

Acme's choice was made that way. The author knew axios and could have stopped there. Instead he asked Claude to research the options first. The report found that axios needs the axios-retry plugin, which hadn't had a release since August 2024. It also found that the plugin doesn't retry timeouts unless you add them to its retry condition. ky covered every requirement with configuration, so Acme uses ky.

Research is noisy, so give it to a subagent and keep only the report:

```text
# Prompt
Use a subagent to research an HTTP client for apps/api's calls to
the rates provider. We need: a timeout per attempt, retries only on
network errors, timeouts, 429 and 5xx, Retry-After honored, Zod
validation, Node 24 and ESM. Compare axios with axios-retry, ky, got
and undici against their current docs and the npm registry: last
release, maintenance, and what each needs beyond configuration.
Test the top two in a scratch folder against a small mock server:
a 503 with Retry-After, a dropped connection, a 404, a bad body.
Report a recommendation with a source for every claim.
```

Read the report like a colleague's. Open the sources it cites, especially release dates and defaults, which change fastest. Then commit it to `docs/decisions/` (Acme's is `http-client.md` at tag `ch05`), so the next "why not axios?" gets an answer, not a rerun.

### Record the decision where Claude will read it

A decision in a chat is gone by the next session. Acme records its choices in the House libraries section of `CLAUDE.md` (Chapter 3): ky for HTTP, TanStack Query for server state in React, and the shared Zod schemas for validation. The last line asks Claude to check with you before adding anything that overlaps them. Now "add retries" means "configure ky," in every session, for everyone on the team.

Teams already on axios can record that instead, with axios-retry and a retry condition that includes timeouts. For a large provider API with an OpenAPI spec, [openapi-fetch](https://openapi-ts.dev/openapi-fetch/) gives typed calls on top of a ky instance.

### Tell Claude what it can't see

Some facts aren't in the code at all, such as where it runs. In Cloud Functions, a module-level `Map` is not a cache. Each instance has its own memory, instances don't share it, and a cold start begins from scratch. Firebase's [tips for Cloud Functions](https://firebase.google.com/docs/functions/tips) say there's no guarantee that state survives to the next invocation. Claude can't infer that from `fx-client.ts`, so say it in the prompt, and keep it in `.claude/rules/fx-api.md`:

```text
# Prompt
Write apps/api/src/services/fx-client.ts with the house libraries
in CLAUDE.md, following .claude/rules/fx-api.md. Use only
getRatesForDate. Put the whole policy on one ky instance: 3 seconds
per attempt, 10 in total, 3 attempts on network errors, timeouts,
429 and 5xx, and Retry-After capped at 5 seconds. Don't write a
retry loop, a backoff or a sleep; if ky can't do something, stop and
tell me. This runs in Cloud Functions, where a module-level Map is
per instance and lost on cold starts, so it isn't a cache. Cache
rates in Firestore in fx-rates.ts: past days for good, today's for
one hour. Show me the plan before you write code.
```

The policy comes back as configuration, not code:

```ts
// apps/api/src/services/fx-client.ts (excerpt)
client ??= ky.create({
  baseUrl: c.baseUrl(), // trailing slash + relative paths keep /v2
  fetch: c.fetch,
  timeout: 3_000, // per attempt
  totalTimeout: 10_000, // all attempts and waits together
  retry: {
    limit: 2, // 3 attempts in total; GET is safe to retry
    statusCodes: [429, 500, 502, 503, 504], // and network errors
    afterStatusCodes: [429, 503], // wait for their Retry-After
    maxRetryAfter: 5_000,
    retryOnTimeout: true,
    jitter: true,
    backoffLimit: c.retryDelayMs,
  },
});
```

Each line is a decision you can review in seconds. Ten seconds in total sits well inside Firebase Hosting's 60-second timeout for the `/api/**` rewrite. ky's default retry methods leave out POST. If someone later adds a write to this client, it isn't retried by accident; a write needs idempotency first (Chapter 6). The rest of `apps/api/src/services/fx-client.ts` (at tag `ch05`) is small, and it's yours. `toFxError` maps ky's errors onto Acme's five `FxError` codes. `getRates` validates the body with `.json(RatesResponse)`, and its path is typed as `keyof paths`, so an invented endpoint fails `npm run typecheck`.

The cache is in `fx-rates.ts`. `ratesFor(date, base)` reads the Firestore document `fxRates/{date}_{base}` and calls the provider only on a miss. A past day's rates are final, so they're kept for good. Today's might still change, depending on the provider, so they're fresh for an hour. A `Map` keeps one honest job: concurrent requests on one instance share a call in flight, and each entry is deleted when the call settles. `firestore.rules` denies all client access to `fxRates`; only the Admin SDK touches it. Submit converts through `ratesFor` and the shared `convertToUsd`, and stores the provider's date, so a Saturday submission records Friday.

## Keep the API key in Secret Manager, never in a prompt

In production, the provider's API key lives in Cloud Secret Manager, declared with `defineSecret` and bound to the `api` function. The base URL isn't secret, so it's a plain string parameter.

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

The Firebase docs say a secret is available only to functions that bind it, and advise checking for an empty value, as the getter does. Set the production value from your own terminal:

```bash
firebase functions:secrets:set FX_API_KEY
```

Locally, `FX_BASE_URL` goes in `apps/api/.env`, and a sandbox key goes in the git-ignored `apps/api/.secret.local`, which the Functions emulator reads. The [Firebase configuration docs](https://firebase.google.com/docs/functions/config-env) explain the file order.

Now keep the key away from Claude. Sessions are saved to disk as transcripts, and anything in context can end up in a log, a commit or a fixture. Deny reads of the secrets file in the shared `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(./apps/api/.secret.local)"],
    "allow": ["WebFetch(domain:docs.rates.example)"]
  }
}
```

A `Read` deny also blocks edits to that path, but it doesn't stop a script Claude runs from opening the file. It's a guardrail; the sandbox is the wall (Chapter 11). The [permissions docs](https://code.claude.com/docs/en/permissions) explain the rule syntax. Then build three habits:

- Never paste a key into a prompt, even "just to debug." Give Claude the error and the status code.
- Use a separate sandbox key for development and CI, and rotate it if it leaks.
- For fresh fixtures, have Claude write the recording script, and run it yourself.

## Make Claude prove the configuration does what you think

Configuration is still code you have to test. A typo in `statusCodes` reads fine and fails silently. So does one easy trap: ky only retries a status it would throw for, so `throwHttpErrors: false` quietly turns status retries off. Only a test notices.

In the opening story, the mock came from the same misunderstanding as the client. So build test doubles from real responses. Record a handful from the provider's sandbox, such as a weekday, a weekend and a second currency, and save them under `apps/api/test/fixtures/rates-provider/`. The rules file forbids inventing or hand-editing one. Then ask for tests that check your policy, not ky's internals:

```text
# Prompt
Write apps/api/test/fx-client.test.ts. Pass a fake fetch through
configureFx that replays the recorded fixtures; don't mock ky.
Prove that a 503 is retried and then succeeds, a 429 waits for its
Retry-After, a 400 is tried once and becomes rejected, a body that
fails RatesResponse becomes bad_response, and so does a 200 with an
HTML page. List the cases first. Then run npm test and paste the
output.
```

Then break the configuration on purpose. Set `limit` to 0 and check that the 503 test fails. A test that still passes isn't testing your policy.

Ask for the same kind of tests for `fx-rates.ts`, with an in-memory stand-in for Firestore and a fake clock, so they run in plain `npm test`: a past day calls the provider once, today's copy is fetched again after an hour, and two concurrent calls make one provider call. The finished tests are in `apps/api/test/` at tag `ch05`. At tag `ch07`, an emulator test adds the real thing: the second submit of the day reads its rate from `fxRates`. Chapter 7 goes deeper into reviewing test lists.

**Add a contract test against the live sandbox.** Unit tests can't tell you the provider changed last night. A contract test can: it calls the real sandbox and validates the response with the same schema.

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

Everyday `npm test` runs skip it. Run it on a schedule in CI with `FX_CONTRACT=1` and the sandbox key from your CI secret store (Chapter 12). Zod drops unknown fields, so a new field still passes. A renamed, removed or retyped field fails, and the Zod error names it, before your users notice.

## Show the failure to the user, and enforce the choice in review

Someday the provider will be down when someone clicks Submit. Decide now what happens, and write it down, so Claude doesn't pick a behavior quietly mid-task.

Acme's decision: if no rate is available, the submit fails and the expense stays a draft. Nothing is converted with a guessed or stale rate. The API turns every `FxError` into one documented error, using the `HttpError` class and error handler in `apps/api/src/errors.ts`. They're part of the starter repo, and Chapter 6 walks through them:

```ts
// apps/api/src/app.ts (excerpt)
import express, {
  type ErrorRequestHandler, type RequestHandler,
} from "express";
import { HttpError, errorHandler } from "./errors.js";
import { expenses } from "./routes/expenses.js";
import { fx } from "./routes/fx.js";
import { FxError } from "./services/fx-client.js";
// ... the app, its routes, noRoute and badJson

// The internal FX code goes to the logs; callers get one stable error.
const fxErrors: ErrorRequestHandler = (err, _req, _res, next) => {
  if (!(err instanceof FxError)) return next(err);
  console.error("rates provider failed", err.code, err.message);
  next(new HttpError(err.code === "rejected" ? 502 : 503,
    "fx_unavailable", "Exchange rate unavailable.",
    "Your draft is saved. Try submitting again in a few minutes."));
};

app.use(noRoute);
app.use(badJson);
app.use(fxErrors); // must come before errorHandler
app.use(errorHandler);
```

Alert on `rejected` in the logs; it usually means a bad key. The user gets one stable code, which `SubmitError.tsx` turns into words: "We couldn't get today's exchange rate. Your draft is saved."

### Preview the rate, and let TanStack Query own the browser side

Better still, show the dollar amount before Submit. A read-only endpoint, `GET /api/v1/fx/rate?currency=EUR&date=…`, returns the rate through `ratesFor`. The browser converts with the same shared `convertToUsd` as submit, and the server converts again at submit, because the UI only explains. In the browser, TanStack Query owns caching, deduping, retries, and loading and error states:

```ts
// apps/web/src/queries/fx.ts (excerpt)
export const fxKeys = {
  all: ["fx"] as const,
  rate: (currency: string, date: string) =>
    [...fxKeys.all, "rate", currency, date] as const,
};

/** One rate per currency and day. The amount isn't in the key, so typing
 *  never refetches; the form converts with the shared rule. */
export function useFxRate({ currency, date }: RateInput) {
  return useQuery({
    queryKey: fxKeys.rate(currency, date),
    queryFn: ({ signal }) => getFxRate({ currency, date }, signal),
    enabled: currency !== "USD", // USD is 1: nothing to ask
    retry: retryFxRate, // don't stack retries on the server's
  });
}
```

The key is a design decision, so make it yours, not Claude's. It holds what the query depends on and nothing else, so typing an amount never sends a request. Claude may also offer `placeholderData: keepPreviousData` to stop the preview flickering when the currency changes. Turn it down here: for a moment, the form would convert with the previous currency's rate.

Because TanStack Query owns retries here, the web app's ky instance in `http.ts` sets `retry: 0`, so the two layers don't multiply. The `QueryClient` never retries a 4xx, because a 401 won't fix itself. Count retries across every tier, too: the server already retried the provider before it answered `fx_unavailable`, so `retryFxRate` doesn't retry that error again. Stacked, the two rounds would keep a spinner up for most of a minute. The form's `FxPreview` shows nothing for USD or an empty amount, a hint while loading or on error, and then "≈ $46.08 USD at 1.0842". On a Redux app, [RTK Query](https://redux.js.org/toolkit/rtk-query/overview) plays the same role.

### Enforce the libraries, don't just request them

`CLAUDE.md` is a request. It works most of the time, and the misses look reasonable in a diff. So check where Claude can't skip the check. Add the rule to the "Always check" list in `REVIEW.md`, which the managed Code Review service reads from your default branch (Chapter 11):

```markdown
## Always check
- No hand-written retry loops, backoff, sleeps or Retry-After
  parsing, and no data fetching in useEffect. ky and TanStack
  Query own that (House libraries in CLAUDE.md)
```

A linter goes one step further, because it runs every time. ESLint's `no-restricted-imports` can ban a second HTTP client (Acme's `eslint.config.js` bans axios from tag `ch05`), and `no-restricted-syntax` can flag a code pattern you describe. Before the pull request merges, run one more review in a fresh session, so the reviewer isn't biased toward code it just wrote:

```text
# Prompt
List every HTTP call to the rates provider in apps/api/src. For
each one, give the file and line, the URL path, query parameters
and headers, and the operation in docs/fx-api/openapi.yaml that
it matches. Flag any call, parameter or response field with no
match in the spec, and any retry loop or cache written by hand.
Don't fix anything.
```

A short, boring answer is the goal. When something turns up, fix it and add a test.

## Dos and don'ts

| Do | Don't |
| --------------------- | ------------------- |
| Commit the provider's spec and notes before you write code. | Let Claude build from what it remembers about similar APIs. |
| Have a subagent research the library, test it and cite sources. | Pick a library out of habit, or let Claude pick one silently. |
| Record the choice in the House libraries section of `CLAUDE.md`. | Leave the decision in a chat that the next session can't see. |
| Tell Claude what the runtime hides, such as per-instance memory. | Let a module-level `Map` stand in for a cache in Cloud Functions. |
| Test the retry and timeout policy against recorded fixtures. | Trust configuration because it reads well. |
| Keep keys in Secret Manager, and deny Claude reads of local secret files. | Paste an API key into a prompt, a test or a fixture. |
| Flag hand-rolled plumbing in review and in lint. | Rely on `CLAUDE.md` alone to keep retry loops out. |

## Try it on Acme Expenses

1. Save the rates provider's spec excerpt from this chapter as `docs/fx-api/openapi.yaml`. Generate types with `openapi-typescript`. Then change `RATES_PATH` in `fx-client.ts` to `"/latest"` and confirm that `npm run typecheck` fails.
2. Run the research prompt from this chapter with a different shortlist, such as ofetch and p-retry. Check two of its claims against the sources it cites.
3. On a scratch branch, delete the House libraries section from `CLAUDE.md` and the file `.claude/rules/fx-api.md`, which would otherwise still load. Ask for "a rates client with retries and caching" and review what comes back for hand-rolled plumbing.
4. Add `throwHttpErrors: false` to the ky instance and run `npm test`. Before you ask Claude, explain to yourself why the retry tests fail. Then restore it.

## Remember

> **Build on the provider's real contract, let a library do the plumbing, and write down why.**
>
> - Research the library with sources, then record it in `CLAUDE.md`.
> - Tell Claude what it can't see; a `Map` isn't a cache in Cloud Functions.
> - Test the configuration, and enforce the choice in review and lint.
>
> *From The Principles:* Send each question where its answer lives; Enforce, don't request.
