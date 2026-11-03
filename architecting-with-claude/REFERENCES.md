# References for Architecting with Claude: The Principles

**As of October 31, 2026.** These are the official Anthropic pages behind *Architecting with Claude: The Principles*, grouped by topic. All links were opened while writing and fact-checking the book in October 2026.

Product pages change often, and some of these will have moved or changed by the time you read this. When a page and the book disagree, the page wins.

| Start here | What it is |
| --- | --- |
| [Claude Developer Platform docs](https://platform.claude.com/docs/en/home) | API, models, prompting, tools and evaluation |
| [Claude Code docs](https://code.claude.com/docs/en/overview) | Claude Code setup, configuration and team use |
| [Engineering at Anthropic](https://www.anthropic.com/engineering) | In-depth articles on agents, context, evals and tooling |
| [Claude Academy](https://academy.claude.com) | Free courses |

## Models, pricing and platforms

|  Reference | What it covers |
|  --- | --- |
|  [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview) | Current lineup, context windows, capabilities |
|  [Choosing a model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model) | Starting on a small tier vs a strong tier |
|  [Optimizing for cost and intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) | Trading capability against cost |
|  [Model IDs and versions](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions) | Fixed model IDs and aliases |
|  [Pricing](https://platform.claude.com/docs/en/about-claude/pricing) | Token prices, caching and batch multipliers, regional premiums |
|  [Effort](https://platform.claude.com/docs/en/build-with-claude/effort) | Effort levels and their trade-offs |
|  [Adaptive thinking](https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking) | Letting the model decide how much to think |
|  [Extended thinking](https://platform.claude.com/docs/en/build-with-claude/thinking) | Thinking modes and how thinking is billed |
|  [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) | What counts toward the window |
|  [Claude Platform on AWS](https://platform.claude.com/docs/en/build-with-claude/claude-platform-on-aws) | Anthropic-operated Claude inside AWS; when to choose Bedrock |
|  [Claude on Amazon Bedrock](https://platform.claude.com/docs/en/build-with-claude/claude-on-amazon-bedrock) | Bedrock deployment and feature differences |
|  [Claude models on Google Cloud](https://platform.claude.com/docs/en/build-with-claude/claude-models-on-google-cloud/google-managed) | Google-managed deployment |
|  [Claude in Microsoft Foundry](https://platform.claude.com/docs/en/build-with-claude/claude-in-microsoft-foundry) | Microsoft Foundry deployment |

## Prompting and context engineering

|  Reference | What it covers |
|  --- | --- |
|  [Prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) | Prerequisites: success criteria and tests first |
|  [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Current guidance, including what replaced prefill |
|  [Use XML tags](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags) | Structuring prompts with tags |
|  [Multishot prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/multishot-prompting) | Few-shot examples |
|  [Chain of thought](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/chain-of-thought) | Step-by-step reasoning in prompts |
|  [Long context prompting tips](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips) | Documents first, question last |
|  [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) | Responses constrained to a schema |
|  [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Breakpoints, prefix order, cache lifetimes, pricing |
|  [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) | Estimating tokens before sending |
|  [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing) | Clearing old tool results from long sessions |
|  [Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction) | Summarizing context as it fills |
|  [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) | Progressive disclosure, limits, eligibility |
|  [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) | Writing descriptions and instructions that trigger well |

## Tools and integration

|  Reference | What it covers |
|  --- | --- |
|  [Implement tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use) | Defining tools and controlling tool choice |
|  [Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) | Loading tool definitions on demand |
|  [Programmatic tool calling](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling) | Calling tools from code execution |
|  [Parallel tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use) | Running independent tool calls at once |
|  [Computer use tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool) | Capabilities and security considerations |
|  [MCP connector](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector) | Calling remote MCP servers from the API |
|  [Building agents with the Claude Agent SDK](https://claude.com/resources/articles/building-agents-with-the-claude-agent-sdk) | The agent loop and its building blocks |

### Model Context Protocol

MCP is the open standard Anthropic introduced for connecting AI applications to tools and data. The book cites the 2026-07-28 revision.

|  Reference | What it covers |
|  --- | --- |
|  [Specification overview](https://modelcontextprotocol.io/specification/2026-07-28) | Architecture and building blocks |
|  [Key changes in 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/changelog) | What the latest revision changed |
|  [Server features](https://modelcontextprotocol.io/specification/2026-07-28/server) | Tools, resources and prompts |
|  [Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) | Tool definitions and results |
|  [Resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) | Data the application controls |
|  [Prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts) | Templates the user controls |
|  [Transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports) | stdio and Streamable HTTP |
|  [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) | The remote transport in detail |
|  [Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) | OAuth-based authorization; no token passthrough |
|  [Security best practices](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices) | Confused deputy, token passthrough, session risks |
|  [Enterprise-managed authorization](https://modelcontextprotocol.io/extensions/auth/enterprise-managed-authorization) | Extension for company identity providers |
|  [OAuth client credentials](https://modelcontextprotocol.io/extensions/auth/oauth-client-credentials) | Extension for machine-to-machine access |

## Retrieval and grounding

|  Reference | What it covers |
|  --- | --- |
|  [Introducing Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval) | Contextual embeddings, keyword search and reranking, with results |
|  [Embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings) | Choosing an embedding model; Anthropic points to Voyage AI |
|  [Citations](https://platform.claude.com/docs/en/build-with-claude/citations) | Answers that quote their sources |
|  [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results) | Passing your own search results with citations |
|  [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) | Grounding, quoting and permission to say "I don't know" |

## Evaluation, cost and latency

|  Reference | What it covers |
|  --- | --- |
|  [Define success criteria](https://platform.claude.com/docs/en/test-and-evaluate/define-success) | Specific, measurable criteria |
|  [Create strong empirical evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | Test design and grading methods |
|  [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | Capability vs regression evals, pass@k vs pass^k |
|  [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) | Asynchronous batches at half price; limits and eligibility |
|  [Reducing latency](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-latency) | Model choice, prompt length, streaming |
|  [Streaming messages](https://platform.claude.com/docs/en/build-with-claude/streaming) | Getting output token by token |
|  [Usage and Cost API](https://platform.claude.com/docs/en/manage-claude/usage-cost-api) | Programmatic usage and cost reports |
|  [Usage and Cost Analytics API](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api) | Grouped usage analytics |
|  [OpenTelemetry tracing](https://platform.claude.com/docs/en/manage-claude/opentelemetry) | Traces for Claude API calls |
|  [Set up API tracing](https://platform.claude.com/docs/en/manage-claude/opentelemetry/api) | Server-side trace export |
|  [Set up SDK tracing](https://platform.claude.com/docs/en/manage-claude/opentelemetry/sdk) | Client-side spans from the SDKs |
|  [Agent SDK observability](https://code.claude.com/docs/en/agent-sdk/observability) | Tracing agent runs and subagents |

## Safety, privacy and compliance

|  Reference | What it covers |
|  --- | --- |
|  [Mitigate jailbreaks and prompt injections](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) | Screening, validation and layered defenses |
|  [Reduce prompt leak](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-prompt-leak) | Protecting system prompt contents |
|  [How we contain Claude across products](https://www.anthropic.com/engineering/how-we-contain-claude) | Sandboxing and containment in practice |
|  [API and data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) | Default retention and exceptions |
|  [Zero data retention](https://platform.claude.com/docs/en/build-with-claude/zero-data-retention) | Which features are eligible |
|  [Data residency](https://platform.claude.com/docs/en/build-with-claude/data-residency) | Controlling where inference runs |
|  [Compliance API](https://platform.claude.com/docs/en/manage-claude/compliance-api) | Audit and compliance data access |
|  [BAAs for commercial customers](https://privacy.claude.com/en/articles/8114513-business-associate-agreements-baa-for-commercial-customers) | HIPAA business associate agreements |
|  [Certifications](https://privacy.claude.com/en/articles/10015870-do-you-have-a-soc-2-or-hipaa-certifications) | SOC 2, ISO 27001 and ISO 42001 |
|  [Organization data retention](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) | How long commercial data is kept |
|  [Processor or controller](https://privacy.claude.com/en/articles/9267385-does-anthropic-act-as-a-data-processor-or-controller) | Anthropic's GDPR role |
|  [Claude for government](https://claude.com/government) | Government offerings and authorizations |
|  [Public sector FAQs](https://support.claude.com/en/articles/13756069-public-sector-faqs) | FedRAMP paths and public-sector questions |
|  [Claude in Amazon Bedrock: FedRAMP High](https://www.anthropic.com/news/claude-in-amazon-bedrock-fedramp-high) | GovCloud authorization announcement |
|  [Usage Policy](https://www.anthropic.com/legal/aup) | What Claude may and may not be used for |
|  [Usage policy update](https://www.anthropic.com/news/usage-policy-update) | Changes to high-risk use cases |
|  [Evaluating and mitigating discrimination](https://www.anthropic.com/research/evaluating-and-mitigating-discrimination-in-language-model-decisions) | Testing model decisions for bias |
|  [Trust Center](https://trust.anthropic.com) | Security and compliance documentation |

## Lifecycle and operations

|  Reference | What it covers |
|  --- | --- |
|  [Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) | Model states, retirement notice, schedules |
|  [Commitments on model deprecation and preservation](https://www.anthropic.com/research/deprecation-commitments) | Anthropic's commitments for retired models |
|  [Upgrade between model versions](https://platform.claude.com/docs/en/about-claude/models/migration-guide) | Migration guides by model generation |
|  [API versions](https://platform.claude.com/docs/en/api/versioning) | The version header and breaking changes |
|  [Errors](https://platform.claude.com/docs/en/api/errors) | Error types, retries, request IDs |
|  [Service tiers](https://platform.claude.com/docs/en/api/service-tiers) | Priority Tier (marked legacy) |
|  [Anthropic status](https://status.anthropic.com) | Live service status and incidents |

## Claude Code

|  Reference | What it covers |
|  --- | --- |
|  [Overview](https://code.claude.com/docs/en/overview) | What Claude Code is and how to start |
|  [Settings](https://code.claude.com/docs/en/settings) | Settings files, scopes and precedence |
|  [Managed settings](https://code.claude.com/docs/en/managed-settings) | Organization-wide policy that users can't override |
|  [Permissions](https://code.claude.com/docs/en/permissions) | Allow, ask and deny rules; permission modes |
|  [Hooks](https://code.claude.com/docs/en/hooks) | Deterministic checks on tool calls and events |
|  [Memory](https://code.claude.com/docs/en/memory) | CLAUDE.md files and where they live |
|  [Skills](https://code.claude.com/docs/en/skills) | Packaging reusable instructions |
|  [Subagents](https://code.claude.com/docs/en/sub-agents) | Delegating with separate context and tool lists |
|  [Plugins](https://code.claude.com/docs/en/discover-plugins) | Finding and installing plugins |
|  [MCP in Claude Code](https://code.claude.com/docs/en/mcp) | Server scopes and the project .mcp.json file |
|  [Managed MCP](https://code.claude.com/docs/en/managed-mcp) | Approving MCP servers centrally |
|  [Sandboxing](https://code.claude.com/docs/en/sandboxing) | File and network isolation for the shell |
|  [Security](https://code.claude.com/docs/en/security) | The security model and safeguards |
|  [Headless mode](https://code.claude.com/docs/en/headless) | Running non-interactively in scripts and CI |
|  [GitHub Actions](https://code.claude.com/docs/en/github-actions) | Claude Code in pull requests and CI |
|  [Common workflows](https://code.claude.com/docs/en/common-workflows) | Plan mode, worktrees, reviews and tests |
|  [Monitoring](https://code.claude.com/docs/en/monitoring-usage) | Usage and cost telemetry |
|  [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) | Building your own agents on Claude Code's harness |
|  [Beyond permission prompts](https://www.anthropic.com/research/claude-code-sandboxing) | Why sandboxing cuts approval prompts |
|  [How we built Claude Code auto mode](https://www.anthropic.com/research/claude-code-auto-mode) | A safer alternative to skipping permissions |

## Anthropic engineering articles

These are the longer essays behind the book's core ideas. The most-cited is "Building effective agents". Articles on evals, retrieval and containment appear in the sections above.

|  Reference | What it covers |
|  --- | --- |
|  [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | The augmented LLM, workflow patterns, and when to use agents (Dec 2024) |
|  [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Context as a finite budget; loading context just in time |
|  [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Orchestrator and subagents; token cost vs value |
|  [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | Tool design, naming and evaluation |
|  [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) | Calling tools from code to save context |
|  [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) | Skills and progressive disclosure |
|  [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Work that spans many sessions |
|  [Engineering at Anthropic](https://www.anthropic.com/engineering) | The full, current index of articles |
