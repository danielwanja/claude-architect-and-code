# Glossary

*Short definitions of the terms used in this book.*

## A

**A/B testing** — Running two variants of a prompt, model, or pipeline on comparable traffic and comparing pre-defined metrics to decide which ships. Change one variable at a time so the result is attributable.

**A2A (Agent2Agent protocol)** — An open protocol for communication between independent agents, possibly from different vendors. Agents advertise themselves with an Agent Card and exchange messages, stateful tasks, and output artifacts. Contrast with MCP, which connects an agent to tools and data.

**ADR (architecture decision record)** — A short document that records one architectural decision: its context, the options considered, the choice, and its consequences. ADRs make trade-offs reviewable after the people who made them move on.

**Agent** — A system in which the model directs its own process, choosing which tools to call and when to stop, usually in a loop driven by feedback from the environment.

**Agent-computer interface** — How an agent sees and uses its tools: their names, descriptions, examples and parameters. Design it as carefully as the main prompt, and shape tools so mistakes are hard to make.

**Allowlist / denylist** — An allowlist names what is permitted and blocks everything else; a denylist names what is blocked and permits everything else. Prefer allowlists for production agents, because they fail closed when new tools or destinations appear.

**Augmented model** — A model connected to retrieval, tools and memory, which it decides when to use; also called an augmented LLM. It is the basic building block of every system shape, and often enough on its own.

## B

**Batch processing (Message Batches API)** — Submitting many Messages API requests for asynchronous processing at a discount to standard prices. It suits evaluations, backfills, and bulk generation where latency does not matter.

## C

**Canary** — A release step that sends a small slice of real traffic to a new version before full rollout, so problems surface while their reach is still limited.

**Chunk (chunking)** — A piece of a document that a search index stores and returns as one unit; chunking is splitting documents into these pieces. Chunk boundaries decide what the retriever can find and what the model can cite, so split along the document's own sections where possible.

**Citations** — A platform feature in which Claude links each claim in its answer to the exact passage of the supplied material that supports it. Unlike asking the model to quote its sources, the links are guaranteed to point to real locations in that material.

**Claude Code** — Anthropic's agentic coding tool, available in the terminal, IDE extensions, the desktop app, and the cloud. It reads code, edits files, runs commands, and can run non-interactively in scripts and CI.

**CLAUDE.md** — A Markdown file of standing instructions that Claude Code loads at session start, at managed, user, project, or local scope. It is context the model reads, not an enforced control.

**Compaction** — Replacing the older turns of a long session with a model-written summary, so the work can continue without overfilling the context. It is the main way to keep long-running agent sessions lean.

**Complexity ladder** — This book's ordering of system shapes from simplest to most complex: a single call, an augmented model, a workflow, orchestrator-workers, and an autonomous agent or multi-agent system. Climb one rung only when an evaluation shows the current rung falls short.

**Confused deputy** — A component with legitimate authority that is tricked into using it for someone who lacks that authority. An agent that reaches every downstream system through one powerful service account is the common case.

**Context engineering** — Curating the full set of tokens a model sees at inference time, including system prompt, tools, retrieved data, memory, and history, to maximize the chance of the desired behaviour.

**Context rot** — The gradual decline in a model's ability to recall and use any one fact as the number of tokens in its context grows. It is why filling a large context window is not a strategy in itself.

**Context window** — The maximum number of tokens, input plus output, a model can consider in one request.

**Contextual retrieval** — An Anthropic technique that prepends a short, model-generated explanation of each chunk's place in its document before embedding and BM25 indexing. Combined with reranking, it substantially reduces retrieval failures.

## D

**Drift** — A gradual change in inputs, data, or behaviour that degrades quality over time, such as new query types, an updated corpus, or a model version change.

## E

**Effort** — A setting that trades thoroughness for token efficiency within a single model, shaping text, tool calls and reasoning alike. Turning it up or down is often a better lever than switching models, and it guides spending rather than capping it.

**Embedding** — A dense vector representation of text used for semantic similarity search. Queries and documents must use the same embedding model for scores to be comparable.

**Extended thinking** — Letting Claude reason before it answers. On current models it is adaptive, with the effort setting steering how much the model thinks, and thinking tokens are billed as output whether or not they are shown.

## F

**Few-shot prompting** — Including a small number of worked input-output examples in the prompt to show the desired format and judgement.

## G

**Golden set** — The trusted core of an evaluation: representative inputs labelled by domain experts, with disagreements resolved and the set versioned like code. It is also called a golden dataset and should mirror real traffic.

**Guardrail** — A control that constrains what a system accepts, does, or emits, such as input screening, tool restrictions, output validation, or human approval. Effective guardrails are enforced in code, not only requested in a prompt.

## H

**Hallucination** — Output that is fluent and confident but not supported by sources or fact. Common causes include missing context, poor retrieval, and prompts that reward answering over abstaining.

**Held-out set** — A frozen set of test cases kept apart from prompt tuning and used only for release decisions, so scores are not inflated by overfitting to the cases you iterated on.

**Hook** — In Claude Code, user-defined code that runs automatically at a lifecycle event such as `PreToolUse` or `Stop`. Hooks provide deterministic enforcement that does not depend on the model following instructions.

**Human review (human-in-the-loop)** — A design in which a person reviews, approves, or corrects model outputs or actions at defined points. Items are routed by stakes and confidence, so scarce attention goes to the risky and uncertain cases.

**Hybrid search** — Combining lexical retrieval (such as BM25) with semantic vector retrieval and merging the results, so both exact-term and meaning-based matches are found.

## I

**Ignore test** — This book's check for whether a rule is a real control: if the model ignored the instruction completely, what would stop the bad outcome? If the answer is nothing, the rule must be enforced in code, permissions or infrastructure.

## L

**Least privilege** — Granting a component only the permissions its task requires. For agents, the strongest form is removing unneeded tools entirely rather than guarding them.

## M

**Managed Agents (Claude Managed Agents)** — Anthropic's hosted agent harness, in beta. You configure the agent and its tools; Anthropic runs the loop, the code sandbox and the session history.

**Managed settings** — Configuration, also called managed policy, that administrators push to every machine or account in an organization at the strongest scope. Developers cannot change or override it, so it is where organization-wide rules belong.

**MCP (Model Context Protocol)** — An open protocol, built on JSON-RPC, that standardizes how AI applications connect to external tools and data. A host application runs MCP clients that connect to MCP servers.

**Model judge** — A second model call that grades outputs against a detailed rubric, also called LLM-as-judge. Its scores vary from run to run, so calibrate them against human judgements and watch for biases such as favouring longer answers.

**Model routing** — Sending each request to the smallest or fastest model that can handle it, escalating harder cases to more capable models.

**Model tier** — One of the levels of Claude models that trade capability for speed and price: Haiku for fast, high-volume work, Sonnet for a balance of speed and intelligence, Opus for deep, complex work, and Fable above Opus for long, autonomous, demanding work. Pick the tier by testing it on your hardest common case, not by name.

**Multi-agent system** — An architecture in which several model instances with separate contexts, roles, or tools collaborate, typically coordinated by an orchestrator.

## O

**Observability** — The ability to understand a system's internal behaviour from its outputs: logs, metrics, and traces. For LLM systems it includes prompts, retrieved context, tool calls, tokens, and latency per step.

**Offline eval** — Running a candidate version on a fixed set of test cases, with no risk to users. It is the cheapest first step before shadow tests, canaries and A/B tests.

**Orchestrator-workers** — A pattern in which a central model breaks a task into subtasks at runtime, delegates them to worker models, and synthesizes their results.

## P

**p95 latency** — The response time below which 95 percent of requests complete. Tail percentiles reveal user-visible slowness that averages hide.

**Permissions (deny, ask, allow)** — In Claude Code, rules that name a tool, and optionally a command, path or destination, and say whether to deny it, ask first, or allow it. Rules are checked in that fixed order, so a narrow allow can never override a broad deny.

**Planning mode** — A Claude Code permission mode in which the assistant can read and explore but not edit source files. Use it for changes beyond a few files: the assistant proposes a plan, and a person approves it before any edits.

**Prompt caching** — Reusing a previously processed prompt prefix across requests to cut latency and input cost. Place stable content first; cached entries expire after a short default lifetime unless reused, with a longer option at extra cost.

**Prompt injection** — An attack in which crafted input causes a model to follow attacker instructions instead of its intended ones. Mitigate with least privilege, input isolation, output validation, and human approval for consequential actions.

## R

**RAG (retrieval-augmented generation)** — Retrieving relevant content from an external corpus at request time and supplying it to the model as context for its answer.

**Regression test** — A test case that checks a system still does what it used to do, rerun on every change that touches behaviour. Every diagnosed incident and fixed bug should become one.

**Reranking** — A second retrieval stage in which a more precise model rescores a broad candidate set and keeps only the most relevant results.

## S

**Sandbox** — An operating-system boundary around the code or shell commands an agent runs, limiting which files it can write and which network destinations it can reach. It needs both filesystem and network isolation to be effective.

**Shadow testing** — Running a candidate version on live traffic in parallel with production, without showing its outputs to users, and comparing results offline.

**Skills (Agent Skills)** — Folders containing a `SKILL.md` file of instructions, plus optional scripts and resources, that Claude loads on demand through progressive disclosure. In Claude Code, custom slash commands have merged into Skills.

**SLA (service level agreement)** — A contractual commitment to a level of service, often with remedies if it is missed.

**SLO (service level objective)** — An internal target for an SLI over a time window, such as p95 latency under a set threshold for most of a month. SLOs are usually stricter than the SLA they protect.

**Structured outputs** — A feature that constrains the model's response to a schema you define, so code can read it reliably. It guarantees the shape of the answer, not that its contents are correct.

**Subagent** — A specialized agent with its own context window, system prompt, and tool set, to which a main agent delegates a task and from which it receives a summary.

**System prompt** — Instructions supplied separately from user turns that set the model's role, rules, and context for the whole conversation.

## T

**Three-leg test** — This book's check for indirect prompt injection risk: an agent is dangerous when it holds private data, reads untrusted content and has an outbound channel at the same time. Where all three legs meet, remove one or put a hard gate on the outbound channel.

**Time to first token (TTFT)** — The delay between sending a request and receiving the first output token. It dominates perceived latency in streaming interfaces and benefits from prompt caching.

**Token** — The unit of text a model reads and writes. Pricing, limits, and context windows are measured in tokens.

**Tool use** — The model requesting that the application execute a defined function with structured arguments, then continuing with the result.

**Trace** — A record of one request's path through a system, made of timed spans for each step, such as retrieval, model calls, and tool calls.

## U

**Unit of work** — One instance of the task a system handles, such as one claim submission or one support ticket. It sets the grain of the whole system: what one request, one test case and one line on the cost report are.

## V

**Value pillar** — One of five kinds of business value an AI project can claim: efficiency, transformation, productivity, cost, or performance commitments such as SLAs. Each needs its own metric and baseline; name one as primary and treat the others as guardrails.

## W

**Workflow** — A system in which your code fixes the sequence of model calls and tool calls, using shapes such as prompt chaining, routing, parallelization, orchestrator-workers and evaluator-optimizer. Workflows are more predictable than agents and should be preferred when the steps are known.

## Z

**ZDR (zero data retention)** — An arrangement under which Anthropic does not store customer prompts and responses after the API response is returned. It is enabled per organization by agreement and does not cover every feature.
