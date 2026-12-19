# Chapter 7. Make Cost and Speed Visible

*You cannot tune what you cannot see. A Claude system spends time and money across many steps, and most teams guess which step is slow or expensive. Measure first, attack the largest term, and keep quality on the same screen as cost and speed. Skip that, and you save pennies while the real driver grows.*

A regional freight company gave its dispatchers an assistant for shipment exceptions: a late truck, a refused delivery, a damaged pallet. Within a month, two complaints reached the same desk. Dispatchers said the assistant felt slow. They stared at a blank panel while it worked. Finance said the monthly bill had nearly doubled since a recent release, with no rise in traffic.

The first proposal was to switch models: something faster for the dispatchers, something cheaper for finance. Nobody could say which part of the system was slow or expensive, so the proposal was a guess.

An engineer spent two days adding one trace per request and a cost breakdown per task. The picture changed at once. Generation time was fine; the panel stayed blank because answers appeared only when complete. Most of the real delay sat in a reranking step that scored far more candidates than it needed. The cost jump traced to one line. A developer had put the current date at the top of the system prompt, so the cached prefix never matched again.

Streaming, a smaller candidate set and moving the date fixed all three problems. The model never changed.

## Give latency a budget, and decide which wait matters

A requirement like "answers in under three seconds" is not useful yet. It becomes useful when you split it across stages: routing, retrieval, reranking, tool calls, prompt processing, generation and delivery. Write down how many milliseconds each stage may spend. Then measure each stage against its share. When the target is missed, the budget tells you where to look.

There are two kinds of latency, and they are not interchangeable. **Time to first token** is how long until the first words appear. **Total time** is how long until the whole response is finished. A person reading a chat window feels the first. A downstream system waiting for a complete record feels the second. Decide which one the requirement is about before you tune anything.

That distinction explains streaming. Streaming sends text to the screen as it is generated. It makes a system feel far more responsive, because people see progress almost at once. It does not shorten total generation time, and it does not reduce cost. It is the right fix for a blank screen in a chat interface. It is the wrong fix for a slow overnight job or a program that must parse a complete answer before acting.

Agents multiply latency by the number of turns they take. An agent that makes six sequential calls of two seconds each cannot meet a five-second target, however well you tune any single call. The levers are fewer round trips and parallel work. Independent, read-only lookups can run at the same time. Calls with side effects or ordering constraints should still run one after another.

Parallelism has a price. In Anthropic's multi-agent research system, parallel subagents and tool calls cut research time by up to 90 percent on complex queries. The same system used about 15 times more tokens than chat. You are buying wall-clock time with tokens, so make that trade on purpose.

One rule of order applies to every speed change. Anthropic's latency guidance says to get a prompt performing well first and reduce latency afterward. If you tune for speed before quality is proven, you cannot tell what each cheaper setting gave up.

## Find the dominant cost before you cut anything

Optimization starts with a breakdown, not a technique. Pick one representative task. List every model call it makes, with input tokens, output tokens, cached tokens, latency and retries. A token is the unit models read, write and bill by, roughly a piece of a word. The largest line in that list is the dominant cost. Work on it first.

The arithmetic is simple but often ignored. Cutting a line that is 5 percent of cost in half saves 2.5 percent. Cutting a line that is 60 percent of cost by a tenth saves 6 percent. Teams routinely do the first because the small call is easy to change.

The shape of the breakdown points to the lever. In a contract-review agent, several steps may each send long clause excerpts, while the final memo is short. Repeated long inputs dominate, so caching and context trimming matter far more than a shorter memo. In a long-form drafting workload, output tokens dominate, and output control matters most.

Count tokens before you send, and recount after a model migration. Anthropic notes that newer models use a newer tokenizer, which can produce more tokens for the same text. A budget built on the old count will quietly be wrong.

Tag every call with its task, step, tenant and feature, so cost per task and per owner fall out of your telemetry. The platform's usage and cost reports remain the authoritative bill. Use the Usage and Cost Analytics API for them, which groups usage by model, workspace, API key, user and, on Enterprise, project or cost tag; the older Usage and Cost API is now marked legacy. Reconcile the two weekly. A gap usually means untagged calls, such as retries or background jobs, which are the calls nobody is watching.

## Match the lever to the term it attacks

Each optimization lever attacks one specific term. Choose by the breakdown, not by habit.

| Dominant term | Lever | What it costs you |
| --- | --- | --- |
| The same long prefix on every request | Prompt caching | Stable content must come first; writing to the cache costs more than normal input |
| Large volume that nobody is waiting for | Batch processing | Half price, but asynchronous, no streaming, and up to 24 hours |
| Many easy requests on an expensive tier | Routing by difficulty, effort per route | Misroutes; every route needs its own evaluation |
| Long outputs | Concise instructions and an output cap | Truncation if the cap is too tight |
| Bloated context | Trimming and retrieval tuning | Lost recall if you trim too far |
| A wait that feels long | Streaming | No saving in cost or total time |

**Prompt caching** reuses the processed prefix of a prompt across requests that share it. It cuts both cost and time to first token, and it does not change the output. Its mechanics drive design. Put stable content, such as instructions and reference documents, first. Put variable content, such as the user's question, last. Keep timestamps, user IDs and per-request data out of the cached part, or every request becomes unique. Changing tool definitions invalidates the whole cache. A cache entry is ready only once the first response begins, so warm it with one request before a burst of parallel calls. Then watch the hit ratio. A sudden drop usually means someone moved dynamic content into the prefix.

**Batch processing** runs requests asynchronously at half the standard price. Most batches finish within an hour, but any request not done within 24 hours expires. Results can come back out of order, so match them by ID. Batch suits work nobody is waiting on: nightly evaluation runs, bulk classification, backfills and catalogue updates. It never suits a user-facing flow. Its discounts stack with caching. Check its compliance eligibility before sending regulated data through it, because stateful features can sit outside retention and health-data commitments (Chapter 8).

**Routing** sends easy requests to a smaller, faster tier and hard ones to a more capable tier. Model choice itself lives in Chapter 3. Here the point is evidence. Evaluate each route on its own slice of your test set, and track the misroute rate. A hard request sent to the small tier, then retried on the large one, costs more than routing it correctly the first time. Effort settings follow the same rule: tune them per route, and confirm the cheaper setting does not skip a needed check.

**Output length** drives both cost and generation time, so verbose answers are slow answers. Ask for brevity in sentences or paragraphs rather than word counts, because the model counts tokens, not words. Ask for structured output where it fits; five named fields are shorter than a paragraph and easier to grade. A hard output cap is a blunt tool. It cuts a response off mid-sentence, so set it with room to spare and track how often responses hit it. A rising truncation rate means the cap is eating useful content.

**Trimming context** saves money on every uncached call: drop old turns, redundant chunks and verbose tool results. Every trim also risks removing something the model needed, so it is a good trade only if accuracy holds on your evaluation set.

Every optimization is a change, and Chapter 6 applies. Run the evaluation suite before and after, and keep the change only if quality stays within its threshold.

Consider a retailer that writes descriptions for 400,000 products each season. Its breakdown showed a long style guide made up most of the input tokens, and the job ran overnight. The team moved it to batch processing, put the style guide first with caching, and capped description length. The fastest tier passed the evaluation for simple categories but not for technical electronics, so electronics went to a more capable tier. Each change was tested separately, and the quality gate held throughout.

Write each decision down with its evidence. Record the requirement, the alternatives you measured, the choice, the owner and the condition that would make you revisit it. An unjustified setting gets reversed by the next person who reads the bill.

## Trace every hop, and log by class

Traditional monitoring assumes failures are loud. Systems built on language models also fail quietly. A request can succeed at every layer, return a success code, and still deliver a wrong answer built from a stale document. The same input can take a different path next time. Anthropic's research team reported that it could not see why its agents missed obvious information until it added full production tracing.

A **trace** is the record of one request's journey through your system. A **span** is one step inside it, such as a model call, a retrieval query or a tool use. OpenTelemetry is the vendor-neutral standard for both, and Anthropic supports it at several layers of its platform. Its server-side API tracing is now out of beta, and it emits spans for more than model calls: the requests it sends to your MCP servers, the requests inside a message batch, and compaction in managed agent sessions. The design rule is one trace per user request, with a child span for every stage. Never let a hop start a fresh trace. Carry the trace context across queues, workers, subagents and MCP servers (Model Context Protocol, the standard way to connect tools and data to Claude).

Each span should carry what you will need when something goes wrong: model, token counts and stop reason on model calls; tool, outcome and duration on tool calls. Retrieval spans deserve emphasis. With the index version and chunk IDs on every answer, you can tell a retrieval regression from a model regression.

Logging everything is not a strategy; it is a liability with a storage bill. Classify each signal before you capture it.

| Class | When to capture | Examples |
| --- | --- | --- |
| Structural metadata | Always, every request | Timings, model, token counts, tool names, stop reasons, route |
| Retrieval evidence | Always | Chunk IDs, index version, scores, filters, citation targets |
| Quality signals | Always | Validator results, user feedback, escalations, refusals |
| Content | Sampled or on demand, in a restricted store | Prompts, outputs and tool payloads for debugging |
| Secrets and raw identifiers | Never | Keys, tokens, unredacted account or card numbers |

Treat the telemetry pipeline as a data-protection boundary. Observability tools often have broader access, longer retention and more vendors than your production databases. Redact personal data before it leaves your process, rather than trusting a vendor to scrub it later. Record a pseudonymous user ID, not an email address. If you capture content, send it to a separate store with its own access rules, linked by trace ID. Anthropic's own tracing defaults to metadata only, with content capture as an explicit opt-in.

At scale you cannot keep every trace, so choose which ones to keep. Deciding at the start of a request is cheap but blind; it decides before knowing whether the request failed. Deciding after the trace completes lets you keep every error, slow request, guardrail trigger and negative rating, plus a small random baseline. Pair that with unsampled metrics for rates, latency and token totals. Exported spans are best effort, so use them for debugging and allocation, not as the billing ledger. Keep per-user IDs on traces, not on metrics, where each unique value creates a new series.

## Watch quality beside cost and speed

Once telemetry exists, put a small set of signals on one dashboard for each task type:

- Cost per completed task, including retries.
- Typical and slowest-five-percent latency, plus time to first token.
- Cache hit ratio.
- Output tokens per task and the truncation rate.
- Error, retry and rate-limit rates.
- Agent turns and tool calls per task.
- A sampled online quality score.
- User signals, such as thumbs-down and escalation rates.
- Safety flags, such as a confirmed injection attempt.

Segment every signal by model, prompt version, route and customer tier. A global average hides the one tenant whose costs tripled, or the one route that regressed after a release.

Quality belongs on the same screen because a system can get cheaper and worse at the same time. Offline evaluation tells you a release was good. Online grading tells you it is still good. Sample a fixed share of production traffic and score it with the same checks and graders from Chapter 6. Send low scores and negative feedback to a review queue. Reviewed failures become new regression cases, which closes the loop between monitoring and evaluation.

Expect drift, and know its four sources. Input drift happens when users start asking different things, such as after a product launch. Output drift shows up as changing length, refusal rate or format compliance. World drift happens when the facts change and the index has not caught up. Dependency drift follows a model version change or an upstream data change. Track route and topic distributions for the first, output metrics for the second, and index freshness for the third. Pin model versions in production, and treat a version change as a release that passes the evaluation gate.

Alert on symptoms users feel, not on every internal metric. Good alerts fire on latency over target, quality under the gate, cost per task over budget and rising error rates. Tie each alert to a runbook entry that names likely causes and the first diagnostic step. A cost alert after a deploy should point at the cache hit ratio and the prompt diff. A quality alert after an index refresh should point at retrieval. A cost alert with rising agent turns should point at a loop or a failing tool.

The freight company from the opening wrote that first entry itself: "Cost spike after deploy? Check the cache hit ratio first." It also added a release check that compares the hit ratio on a small canary before full rollout.

## In practice

- Build a cost-per-task breakdown for one representative task, and name its dominant term.
- Write a per-stage latency budget, and state whether first token or total time is the target.
- Check that stable content leads every prompt, and chart the cache hit ratio by prompt version.
- Move one offline job that nobody waits for to batch processing, after checking its compliance eligibility.
- Make one trace ID survive every hop, including queues, subagents and MCP servers.
- Label every logged field as always, sampled or never, and redact before export.
- Add a sampled quality score to the cost and latency dashboard, segmented by route and version.

## Remember

> **Measure where the time and money go, attack the largest term, and watch quality while you do it.**
>
> - Split latency by stage, and decide whether first token or total time matters.
> - Streaming fixes the wait people feel, not the bill.
> - Batch is half price for work nobody is waiting on.
> - One trace per request: log structure always, content rarely, secrets never.
