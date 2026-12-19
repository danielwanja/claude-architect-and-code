# Chapter 3. Pick the Model, Then Spend Context Deliberately

*Two decisions shape the quality and cost of every request: which model answers it, and what you put in front of that model. Both are budgets. Choose the model by reputation and you overpay on easy work or fail on hard work. Fill the context carelessly and you pay for tokens that make the answers worse.*

A regional bank built an assistant to help branch staff answer questions about account rules and fees. The team chose the most capable model available, reasoning that banking mistakes are expensive. They pasted the full policy manual into every request, because it fit. At the top of the system prompt they added the employee's name and the date, so answers felt personal.

The pilot was accurate on hard questions, but slow, and the first monthly bill alarmed finance. Worse, answers sometimes quoted an outdated fee schedule buried in the middle of the manual. Prompt caching was switched on, yet the bill showed no savings at all.

A review found three separate problems. Most questions were simple lookups, and a faster tier handled them just as well when tested. The full manual diluted the model's attention, so an old passage sometimes beat the current one. And the name and date at the very top made every request unique, so the cache never matched anything.

Nobody had chosen badly on purpose. The team had simply treated the model and the context as free. The fixes were a measured tier choice, retrieval of relevant sections, and one line moved to the bottom.

## Choose the model by the hardest common case, then let evaluations move you

Model choice is a requirements decision, not a leaderboard decision. Ask four questions of the task. How hard is the hardest common case? Who is waiting, and for how long? What may one completed task cost? Where may the data go? The answers point to a tier, an effort level and a platform, and all three belong in the same decision.

Claude models come in tiers that trade capability for speed and price. Names and version numbers change; the shape of the ladder does not.

| Tier | Character | Typical fits |
| --- | --- | --- |
| Haiku | Fastest and lowest price; built for volume | Classification, extraction, routing, screening, small subagent tasks |
| Sonnet | Balance of speed and intelligence | Everyday coding, analysis, content creation, agentic tool use |
| Opus | Deep capability for complex work | Long-running coding agents, enterprise knowledge work, accuracy-critical analysis |
| Fable, the tier above Opus | Highest capability, slower; needs 30-day retention (Chapter 8) | Hours-long agent sessions, deep multistep research, demanding reasoning |

### Two honest ways to start

Anthropic describes two legitimate starting strategies. Efficiency-first builds on the smallest tier and upgrades only for a specific capability gap; it suits high volume and checkable outputs. Capability-first builds on a strong tier, then steps down over time; it suits complex, accuracy-critical work. When unsure, Anthropic suggests starting on the Opus tier.

Both strategies end in the same place: an evaluation set. An eval is a collection of representative test cases with known good outcomes. Anthropic calls a good evaluation set the most important step in model selection. Without one, every model decision is an opinion. Fifty to two hundred cases is a workable start, if you include the hardest tenth.

Consider an insurer with two workloads. Classifying 40,000 claim emails a day, with adjusters correcting labels, is efficiency-first territory. If one category keeps failing, treat it as a prompt problem until evaluations prove otherwise. Drafting twenty coverage-dispute positions a day for counsel is different. An error there costs far more than tokens, so start strong and step down only with evidence.

### Compare cost per completed task, and price the tail

Per-token price is the wrong unit. A cheaper tier that triggers retries or human rework can cost more per resolved case. Compare configurations on cost per completed task instead.

Price the hard tail, not the median. The hardest tasks run longer, call more tools and think more. In one of Anthropic's internal runs, two problems carried 43 percent of the spend. Chapter 7 covers operating these costs in production.

### Upgrades are changes you test, and platforms can decide first

Each model ID names a fixed version. Improvements ship under a new ID; the old one does not quietly get better. That makes every upgrade a change you evaluate. Keep the model ID in configuration, run your eval suite against the candidate and roll forward when it passes.

The same model is offered on several cloud platforms. The platform decides who processes the data, which compliance regimes apply and which features exist. For a regulated workload, the platform decision can come before the tier decision. Confirm that every feature your design depends on is available where you must run.

Finally, resist combining tiers by default. Anthropic's measurements found that when the work was one dependent chain fitting in one context, the strong model alone at lower effort did better. Add routers or cheap workers only when the work divides cleanly and the numbers say so.

## Turn the effort dial before you switch models

Effort is a setting that trades thoroughness for token efficiency within a single model. Anthropic's guidance says tuning effort is often a better lever than switching models.

Effort shapes the whole response, including text, tool calls and reasoning. It is guidance, not a hard budget, so use an output cap when you need a firm ceiling. Changing the request-level setting mid-conversation can invalidate the prompt cache, so hold it steady within a session. Current models also accept an effort change inside the conversation itself, as a per-message setting, which keeps the cache; use that when one step of a long session needs more or less thought.

### Thinking is adaptive, and you pay for it whether you see it or not

Extended thinking lets Claude reason before it answers. On current models, thinking is adaptive: the model decides per request whether to think and how much, and effort steers it. For easy tasks you lower effort rather than switching thinking off.

Thinking tokens are billed as output, whether or not you display them. Hiding the thinking changes what you see, not what you pay. Thinking earns its latency on multi-step reasoning, planning and agent loops that weigh tool results. It rarely pays on extraction, classification or reformatting.

### Escalate only the failures

Run every task at a low setting, then re-run only the failures at a higher one. In Anthropic's measurement on a coding benchmark, this solved more tasks at lower average cost than running everything high. It needs a reliable failure signal, such as tests, so it suits overnight batches rather than live chat.

### Match the lever to the symptom

Before changing effort or tier, ask which lever the failure points to.

| If you see this | Reach first for | Not the first move |
| --- | --- | --- |
| Wrong format or tone | Examples, format instructions, structured outputs | A bigger model |
| Right on easy cases, wrong on hard reasoning | Effort and thinking, then a higher tier | More rules in the prompt |
| Too slow or too costly | Lower effort, smaller tier, caching | Longer instructions |
| Invents facts about supplied documents | Grounding: quotes, citations, permission to say "I don't know" | Raising effort alone |
| Quality drops late in long sessions | Compaction, clearing old tool results, notes | A larger context window |
| Ignores a policy under clever framing | Enforcement outside the prompt (Chapter 8) | Capital letters in the prompt |

## Treat prompts as versioned components, not prose

A production prompt is a software component with an interface, inputs and tests. Anthropic's prompting guidance assumes three things before you tune: clear success criteria, a way to test against them, and a first draft. A prompt change without a test is a guess.

### Give the system prompt one stable job

The system prompt holds what is true for every call: role, audience, behavioral rules, output format and tool guidance. Whatever changes per request, such as the question and user data, goes in the user turn. This split keeps instructions clean and creates the stable prefix that caching needs.

Write at the right altitude. One failure is a brittle rulebook of if-then cases; the other is vague guidance that assumes context the model lacks. Aim between them. Start minimal, and add an instruction only when it fixes a failure you actually observed.

Explain the reason behind each rule. "Never use ellipses" works less well than saying the output feeds a text-to-speech engine that cannot pronounce them. With the reason, Claude generalizes to cases the rule never listed. And drop the shouting: newer models follow instructions closely, and emphatic capitals can make them over-apply a rule.

### Separate instructions from data, and put long documents first

Production prompts mix instructions, documents, examples and untrusted user input. Wrap each kind in its own clearly named tag so the model cannot confuse them. Place long documents near the top and the question at the end. Anthropic reports this can improve quality by up to 30 percent on complex multi-document inputs. Asking Claude to quote relevant passages before answering grounds it further.

### Make the prompt a template with a version number

A template separates fixed, reviewed text from named slots filled at runtime. A retailer writing product descriptions for 30 storefronts had four services gluing prompts together, each worded differently. One shared template gave it a single place to change tone and one eval suite.

Log the template version, model ID and effort setting with every request. When quality drops, you can tell whether the prompt, the model or the input changed. Re-run the evals on every prompt or model change; a prompt tuned for one model is not automatically right for the next.

### Choose the technique by the failure you see

Zero-shot means clear instructions with no examples. It is the right default, not a weakness. Few-shot means adding worked input-output examples, and it is the strongest signal for format, tone and labeling conventions. Use three to five, relevant to the real task and diverse enough to cover edge cases. Five near-identical examples teach the wrong lesson: if every sample is short and positive, so is the output.

For multi-step logic, rely on built-in thinking with general guidance such as "think thoroughly", rather than scripting each step. When code must read the output, use structured outputs, which constrain the response to a schema you define. Still check that the response finished, and validate business rules the schema cannot express.

One boundary matters here. A rule written in the prompt is a request, not enforcement. Chapters 4 and 8 cover the controls that enforce it.

## Spend the context window like a budget, because attention runs out

The context window is everything the model can see in one request, measured in tokens. A token is a chunk of text, often part of a word. Anthropic frames the goal in one line: find “the smallest set of high-signal tokens that maximize the likelihood of your desired outcome.”

The reason is not only cost. As token count grows, the model's ability to recall and use any one fact declines. Anthropic calls this context rot. It is gradual, not a cliff, which is why it hides so well. A large window is capacity, not strategy; it lets you include more without making the model attend equally to everything.

### Everything counts, so measure before you trim

The window holds the system prompt, every message, tool definitions, documents, tool results, earlier thinking and the output itself. Tool definitions cost tokens even when unused, and in agent loops tool results are often the largest item. Caching does not remove tokens from the window.

Measure first. You can count tokens before sending, and every response reports its usage. Tokenizers also change between model generations, so recount whenever you migrate.

### Load just in time, not just in case

Preloading everything is fast but pays for unused tokens and invites context rot. Just-in-time loading keeps lightweight references, such as file paths or saved queries, and fetches content with tools when needed. Most production agents end up hybrid: a small, always-needed core up front, exploration for the rest.

A software company's customer-success agent loaded a 180,000-token account history into every request. Answers were slow and often missed the latest ticket. The redesign loaded a 2,000-token summary plus tools to fetch tickets on demand. Input fell sharply, and accuracy on recent tickets rose because they were no longer buried.

### Keep long sessions lean

Agent sessions grow with every tool call and turn. Compaction, which replaces older turns with a model-written summary, is the primary strategy for long-running work. Tune any summarizer for recall first, then trim for precision. Clearing stale tool results is the lightest touch. Structured notes let an agent save progress outside the window, and subagents explore in clean windows and return summaries.

Refuse one shortcut: truncating a required policy to its first few pages. It saves tokens by discarding what the task needs. Retrieval and caching save tokens without losing content.

## Put stable content first so the cache can reuse it

Prompt caching lets the platform reuse a processed prefix when the start of a request matches a recent one. It cuts time to first token and input cost, and never changes the answer. It is also easy to defeat by accident.

A cache hit needs an identical prefix. The order is tools, then system prompt, then messages, and a change at any level invalidates everything after it. So put stable content first and variable content last. A timestamp, request ID or user name at the top makes every prefix unique. That was the bank's problem.

Three more mechanics shape the design. The default cache lifetime is short and refreshes on each use, which suits steady traffic; a longer lifetime suits bursts with long gaps. A cache write costs more than an ordinary request, so caching a prompt that never repeats raises cost. And prompts below a minimum length are not cached, with no error. Zero cache reads in the usage report means nothing was reused.

Within a session, hold the tool set, effort and thinking settings steady. Changing any of them at the request level invalidates part of the cache; a per-message effort change is the exception.

### Build prompts from modules, ordered from most shared to least

Assemble each request from versioned blocks: organization-wide rules, then domain policy, then task instructions and examples, then the request itself. That order maximizes the reusable prefix and gives each block one owner. An early module invalidates every cache built on it, so release those on a schedule.

### Package occasional expertise as Skills

Agent Skills extend this idea. A Skill is a folder of instructions, with optional scripts and reference files, that Claude loads when a request matches its description. Loading is progressive. Only a short name and description, about 100 tokens, load at startup. The instructions load when the Skill triggers, and supporting files load only if needed. When a script runs, only its output enters the context.

A telecom operations team had a 25,000-token system prompt covering five runbooks, and every request paid for all five. As five Skills, a typical request carried a small index plus one runbook. The description decides whether a Skill ever runs, so state what it does, when to use it, and the words users say. Skills are not available on every platform or under every compliance regime, so check first. Chapter 4 applies the same on-demand idea to tools.

## In practice

- For your top workload, write down the hardest common case, the latency target and an acceptable cost per completed task.
- Build a 50-case eval set that includes the hardest tenth, before changing model or prompt again.
- Try one step down in effort before you try a different tier.
- Move every timestamp, name and request ID out of the top of your system prompt, then confirm cache reads.
- Put prompts in version control and log template version, model ID and effort with each request.
- Count the tokens in your largest request and list what each component costs.
- Split one oversized multi-workflow prompt into shared modules or Skills that load on demand.

## Remember

> **Fit the model to the task with evidence, then give it the smallest set of high-signal tokens, stable parts first.**
>
> - Tier, effort and platform are one decision; evaluations settle it.
> - Turn effort down before you trade models.
> - Prompts are versioned components with tests, not prose.
> - Stable first, variable last: that is what the cache rewards.
