# Chapter 7. Integrate an API You Don't Own

*When you build on someone else's API, the provider's contract is the only truth. This chapter puts that contract in front of Claude, has a subagent research the library, tells Claude what the runtime hides, and tests against recorded reality.*

**You'll set up:** the provider's spec and notes in the repo, a path-scoped rules file, a House libraries entry in `CLAUDE.md`, recorded fixtures, and a review rule.

A developer at a travel startup asked Claude to integrate a hotel availability API. Claude wrote a clean client, a mock and tests, and everything passed. In staging, every call failed.

The real API wrapped its results in a `data` field, and its date parameter was `check_in`, not `checkin`. Claude had written the client from a general sense of hotel APIs, and the mock agreed with it. The provider's docs existed; they just weren't in the session.

## When to use this playbook

Use it for any outside API your code calls: payments, exchange rates, maps, a partner's service. The provider owns the contract, changes it on its own schedule, and fails in ways your code must survive. Claude knows a lot about APIs in general. That's the danger: general knowledge produces plausible endpoints, and plausible isn't correct.

Don't use it for an internal service whose code is in your repo. There, Claude should read the code. For an API you publish, see Chapter 8.

## The moves at a glance

1. Put the provider's contract in the repo.
2. Have a subagent research the library, then record the choice.
3. Tell Claude what the runtime hides.
4. Test against recorded reality, then break the configuration on purpose.
5. Enforce the choice in review and lint.

## Put the provider's contract in the repo

Acme converts foreign-currency expenses to USD with rates from "the rates provider." Before Claude writes a line, two things go in the repo:

- **The spec.** If the provider publishes an OpenAPI document, commit it as `docs/fx-api/openapi.yaml`, with the date you fetched it at the top.
- **The notes.** Rate limits, retry advice and weekend behavior often live in prose. Save what you rely on in `docs/fx-api/notes.md`, with source links.

No spec? Have Claude draft a minimal one from the saved docs, and check every line yourself. If Claude fetches docs pages, allow only the provider's docs domain, such as `WebFetch(domain:docs.rates.example)`, and treat the pages as untrusted input (Chapter 11).

Use it before any client code exists, while gaps are cheap to fix:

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

Acme's answer surfaced one detail that matters later: a weekend date returns the previous business day's rates.

Make the contract stick with a path-scoped rules file, which loads only when Claude touches matching files (Chapter 3). An excerpt of `.claude/rules/fx-api.md`:

```markdown
---
paths:
  - "apps/api/src/services/fx-*.ts"
  - "apps/api/test/**"
---
- The contract is docs/fx-api/openapi.yaml. Call only operations
  defined there. If you need another one, stop and ask.
- Fixtures in apps/api/test/fixtures/rates-provider/ are recorded
  from the provider's sandbox. Never hand-edit or invent one.
```

The full file also pins the ky instance, the error mapping and the cache.

Then generate types from the spec and type the client's paths with them, so an invented endpoint fails `npm run typecheck`:

```bash
npx openapi-typescript docs/fx-api/openapi.yaml \
  -o apps/api/src/services/fx-api.d.ts
```

**In your repo:** save the spec or doc pages for one outside API you call, and run the read-back prompt against them.

## Have a subagent research the library, then record the choice

Every provider call needs timeouts, retries, backoff and `Retry-After` handling. That plumbing is easy to get subtly wrong, and good libraries have already fixed those bugs. What no library knows is your rules: which failures deserve another try, what the user sees, what may be cached.

Left alone, Claude often writes the plumbing too. Ask for "a client with retries" and you may get a hand-rolled loop, because so much example code looks like that. The fix is a process, not a cleverer prompt.

Research is noisy, so give it to a subagent and keep only the report. Use it before you add a dependency every call will use:

```text
# Prompt
Use a subagent to research an HTTP client for apps/api's calls to
the rates provider. We need: a timeout per attempt, retries only on
network errors, timeouts, 429 and 5xx, Retry-After honored, Zod
validation, our Node version and ESM. Compare axios with axios-retry,
ky, got and undici against their current docs and the npm registry:
last release, maintenance, and what each needs beyond configuration.
Test the top two in a scratch folder against a small mock server:
a 503 with Retry-After, a dropped connection, a 404, a bad body.
Report a recommendation with a source for every claim.
```

Acme's report found that axios needs a retry plugin, and that the plugin doesn't retry timeouts unless you add them to its retry condition. ky covered every requirement with configuration.

Open the sources the report cites, especially for defaults and release activity, which change fastest. Then commit it to `docs/decisions/`, so the next "why not axios?" gets an answer, not a rerun.

A decision in a chat is gone by the next session. Record it in the House libraries section of `CLAUDE.md`, the excerpt Chapter 3 showed:

```markdown
## House libraries
- HTTP: ky, configured on the instance. No hand-written retry loops.
- React server state: TanStack Query. No fetching in useEffect.
- Validation: the shared Zod schemas.
- Ask before adding a dependency that overlaps one of these.
```

Now "add retries" means "configure ky," in every session, for everyone.

**In your repo:** add a House libraries section that names your HTTP client and your rule against hand-written retries.

## Tell Claude what the runtime hides

Some facts aren't in the code, such as where it runs. In Cloud Functions, a module-level `Map` isn't a cache: each instance has its own memory, and a cold start begins empty. Firebase's [tips for Cloud Functions](https://firebase.google.com/docs/functions/tips) say state isn't guaranteed to survive to the next call. Claude can't infer that from the file, so say it in the prompt and in the rules file.

Use it when you ask for the client itself:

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

The policy comes back as configuration, not code. This is what to check in Claude's output:

```ts
// apps/api/src/services/fx-client.ts (excerpt)
client ??= ky.create({
  timeout: 3_000, // per attempt
  totalTimeout: 10_000, // all attempts and waits together
  retry: {
    limit: 2, // 3 attempts in total; GET is safe to retry
    statusCodes: [429, 500, 502, 503, 504], // and network errors
    afterStatusCodes: [429, 503], // wait for their Retry-After
    maxRetryAfter: 5_000,
    retryOnTimeout: true,
  },
});
```

Each line is a decision you can review in seconds. The full file, with the base URL, jitter and the error mapping, is in the repo at tag `ch07`.

Don't let Claude decide mid-task what happens when the provider is down. Decide it first and write it in the spec. Acme's answer: the submit fails, the expense stays a draft, and the caller gets one stable error code.

**In your repo:** write down one fact about where your code runs that the code doesn't show, and add it to the rules file for that area.

## Test against recorded reality, then break the config on purpose

Configuration is code you have to test. A typo in `statusCodes` reads fine and fails silently. So does one trap: ky retries only a status it would throw for, so `throwHttpErrors: false` quietly turns status retries off. Only a test notices.

In the opening story, the mock shared the client's misunderstanding. So build test doubles from real responses. Record a handful from the provider's sandbox, such as a weekday, a weekend and a second currency, and commit them as fixtures. The rules file forbids inventing one.

Use it once the fixtures are committed:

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

Then break the configuration on purpose. Set `limit` to 0 and check that the 503 test fails. A test that still passes isn't testing your policy. Ask for the same kind of tests for the cache, with a fake clock.

Unit tests can't tell you the provider changed last night. A contract test can. Run it on a schedule in CI against the real sandbox, with the same schema, and a renamed field fails before users notice (Chapter 12).

**In your repo:** pick one retry or timeout setting in your client, set it to zero, and see whether any test fails.

## What to enforce

Keep keys out of the session (Chapter 5). For an outside API, add two habits. Use a separate sandbox key for development and CI. And have Claude write the fixture-recording script, then run it yourself.

`CLAUDE.md` is a request, and its misses look reasonable in a diff. So add the rule to the "Always check" list in `REVIEW.md` (Chapter 11). Acme's entry:

```markdown
## Always check
- No hand-written retry loops, backoff, sleeps or Retry-After
  parsing, and no data fetching in useEffect. ky and TanStack
  Query own that (House libraries in CLAUDE.md)
```

A linter goes one step further, because it runs every time. ESLint's `no-restricted-imports` can ban a second HTTP client; Acme's `eslint.config.js` turns away axios, got and node-fetch.

**In your repo:** add one lint rule that bans the HTTP client you decided against.

## How you know it worked

Review in a fresh context (Chapter 11). Use it before the pull request merges:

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

**In your repo:** run the audit prompt against one outside API your code already calls, and fix the first mismatch it finds.

## Checklist for your repo

- [ ] Put an outside API's spec and notes in the repo before Claude writes a client for it.
- [ ] Add the decisions, gotchas and misleading code that the repo doesn't reveal.
- [ ] Move rules for one area into `.claude/rules/` with a `paths:` filter.
- [ ] Check for files outside scope, invented APIs, swallowed errors, duplicated logic and new dependencies.

## Try it

1. **On your own repo:** pick one outside API your code calls. Save its spec, or the doc pages you rely on, in the repo. Run the read-back prompt and check each answer against the place it cites.
2. **On Acme Expenses:** run the research prompt with a different shortlist, such as ofetch and p-retry. Check two of its claims against the sources it cites.
3. **On Acme Expenses:** add `throwHttpErrors: false` to the ky instance and run `npm test`. Before you ask Claude, explain to yourself why the retry tests fail. Then restore it.

## Remember

> **Build on the provider's real contract, let a library do the plumbing, and write down why.**
>
> - Research the library with sources, then record it in `CLAUDE.md`.
> - Tell Claude what it can't see; a `Map` isn't a cache in Cloud Functions.
> - Test the configuration, and enforce the choice in review and lint.
>
> *From The Principles:* Send each question where its answer lives; Enforce, don't request.

