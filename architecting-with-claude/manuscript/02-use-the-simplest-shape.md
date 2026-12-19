# Chapter 2. Use the Simplest Shape That Works

*Once the outcome is fixed, you must decide how control flows through the system. A single well-equipped model call, a fixed workflow and a self-directing agent are very different machines. Too little structure gives brittle results; too much autonomy buys cost, delay and compounding errors the task never needed.*

A large public university wanted Claude to answer student service requests: financial aid questions, registration holds, housing changes, transcript orders. Its engineers designed a "team" of five agents. There was an intake agent, an investigator, a policy expert, a writer and a reviewer, each free to call the others. On a dozen hand-picked requests, the demo was superb.

Term start told a different story. A single request sometimes set off dozens of model calls, so cost per request swung wildly. When a student was told the wrong deadline for a registration hold, nobody could say which agent had caused it. Rerunning the same request produced a different conversation between the agents each time.

The rebuild was almost boring. Code sorted each request into one of six known types. Each type got a short, fixed sequence: look up the student's record, apply the published rules in code, have Claude draft the reply, and check it before sending. Only one rare type, appeals with unpredictable supporting documents, kept an agent. That agent got a cap on its steps and a staff sign-off. Costs became predictable, and every failure now pointed to a single step.

## Design all four stages, especially the one teams forget

An end-to-end AI system is more than a model call behind an API. It has four stages. The input stage accepts and shapes requests. The processing stage is where the model and tools do the work. The output stage validates and delivers results. The feedback stage turns production experience into improvements. Teams usually design the first three and bolt on the fourth after something breaks.

Follow one request to see why each stage matters. A health plan member asks, "Is my knee MRI covered, and what will I owe?" The input stage confirms who the member is and loads only what this task needs: plan, deductible status and network tier, not the full claims history. It masks identifiers the model does not need. It tags the request with a trace identifier that ties every later step together. A cheap classifier labels it a "coverage and cost" question, so the right focused path handles it.

In processing, code retrieves the plan sections on imaging and the cost-sharing table. Claude reads the policy language and decides which rule applies. A small calculator tool does the deductible arithmetic, because exact sums belong in code. In output, the answer arrives in a fixed format. Format alone proves little, so the system also checks that every coverage claim cites a retrieved passage and that the cost matches the calculator. A failed check triggers one retry, then a handoff to a human specialist.

Then the member clicks "this didn't answer my question." That signal is stored with the trace, the passages and the output. A weekly review samples poor and failed answers and labels the cause: wrong passage, misread passage, missing plan data or misclassification. Each labeled failure becomes an evaluation case, or eval: an input with a known good answer, rerun after every change. The fix targets the faulty component and is checked against all earlier cases. That loop of failure, diagnosis, test case, fix and regression check is what lets you start simple safely. Chapter 6 covers evals; Chapter 7 covers tracing.

## Workflows follow your code; agents choose their own next step

The basic building block is the augmented model: Claude plus retrieval, tools and memory. Retrieval supplies facts the model does not have. Tools let it take actions and get exact results. Memory carries state beyond one call. The member-services path above is one augmented call wrapped in code. Anthropic's guidance on building agents notes that, for many applications, a single well-optimized call with retrieval and examples is enough.

When one call is not enough, the next question is who owns the control flow. In a workflow, your code fixes the sequence of model calls and tool calls. In an agent, the model decides what to do next and when to stop. A workflow can make six model calls and still be a workflow. An agent can be one model with three tools and still be an agent. Count decisions, not calls.

The trade-off is direct. Workflows are predictable, their cost and delay can be estimated, and each step can be tested on its own. Their risk is rigidity when an input falls outside the designed path. Agents handle open-ended work, but cost and delay vary with difficulty, and errors can compound. Anthropic's guidance frames it simply: agentic systems trade latency and cost for better task performance. Make that trade only when the task needs it.

Five workflow shapes cover most structured problems. Learn each by its trigger and its typical failure.

| Shape | How it works | Use it when | Typical failure |
| --- | --- | --- | --- |
| Prompt chaining | Fixed sequence of calls, with code checks ("gates") between steps | The task splits cleanly into known steps | Early errors flow downstream when gates are missing |
| Routing | Classify the input, then send it to a specialized path | Inputs fall into distinct categories that can be classified accurately | Misclassified inputs go down the wrong path silently |
| Parallelization | Run independent calls at once (sectioning), or the same call several times (voting), and merge in code | Subtasks are independent, or extra confidence is worth paying for | Subtasks that are not truly independent merge inconsistently |
| Orchestrator-workers | A lead model decides the subtasks at run time, delegates them, then combines results | The needed subtasks cannot be predicted from the input | Over-splitting; duplicated or missing work |
| Evaluator-optimizer | One call drafts, another critiques against criteria, in a loop | Criteria are clear and feedback measurably improves the output | No stopping rule, so the loop never ends or rubber-stamps |

A few of these deserve a second look. Routing by difficulty, with easy questions to a smaller model and hard ones to a larger one, is among the strongest cost levers you have. Parallel sectioning lets a safety check run alongside the answer instead of before it, adding protection without delay. The line between parallelization and orchestrator-workers is whether you know the subtasks in advance. If you do, write them in code.

## Choose an agent only when the steps cannot be written down

An agent, in Anthropic's sense, is a model using tools in a loop, guided by feedback from its environment. It takes a goal, plans and acts, checks results and may return to a person for judgment. Agents fit open-ended problems where you cannot predict the number of steps or hardcode a path. Fixing a bug in a large codebase is the classic case: nobody knows in advance which files matter.

Autonomy needs support that a workflow can skip. Before you approve an agent, confirm it has these four things.

- **Ground truth from the environment.** The agent must see real results, such as tests that run or queries that return data, to correct its course.
- **Stopping conditions.** Caps on steps, budget or time end the loop even when the model does not choose to stop.
- **Bounded capabilities.** The agent holds only the tools its task needs, ideally in a sandbox. Chapter 4 covers this.
- **Human checkpoints.** It pauses before irreversible actions and escalates when it is stuck.

Coding and customer support are two domains where agents have proven valuable. Both have clear success criteria, natural feedback loops and room for human oversight. Coding stands out because automated tests verify the work. Apply the same test to any proposed agent: can it see ground truth, is success measurable, and can a person oversee it? Clear rules, such as a code linter, make the best feedback. A second model acting as judge is generally less robust and adds delay.

### The tools are part of the design

How an agent sees its tools matters as much as its main prompt. Anthropic calls this the agent-computer interface. Describe each tool as you would for a capable new colleague, with examples, edge cases and clear lines between similar tools. Better still, shape the tool so mistakes are hard to make. In one Anthropic coding project, the model kept mishandling relative file paths. Requiring absolute paths made the problem disappear. A few well-chosen tools also beat wrapping every available endpoint. Often a better tool makes a simpler shape sufficient.

### See everything the system does

Frameworks make it easy to start, but their abstractions can hide prompts and responses and tempt teams into extra complexity. Anthropic's advice is to begin with the model's API directly and to understand any framework you adopt. Wrong assumptions about what happens under the hood are a common source of failure. Whatever you choose, you must be able to see every prompt, tool call and response in a trace. Without that, the feedback loop breaks.

### Decide who runs the loop

Once a design needs an agent, a second choice follows: build the loop or rent it. You can write the loop yourself on the Messages API, which gives the most control. You can run Claude Code's own loop inside your service through the Claude Agent SDK. Or you can use Claude Managed Agents, Anthropic's hosted harness, in beta: you configure an agent and its tools, and Anthropic runs the loop, the sandbox where it executes code, the session history, caching and compaction. It suits long-running and asynchronous work, and it also runs on Amazon Bedrock, Google Cloud and self-hosted.

Weigh it like any build-or-buy decision. A hosted harness removes plumbing your team would otherwise own and keeps pace with new models, which matters because, as Anthropic's engineers put it, every harness encodes assumptions that go stale. In exchange, sessions are stateful records that persist until you delete them, so check the retention rules against Chapter 8 before you commit. Managed Agents is not eligible for zero data retention, except self-hosted under older ZDR terms. The visibility rule above still holds: whichever you pick, you must be able to trace every step.

## Climb the complexity ladder one rung at a time

The central advice in Anthropic's guidance is to find the simplest solution possible and add complexity only when needed. Turn that into a ladder. Start on the bottom rung, and climb only when you can name the problem the next rung solves.

| Rung | Shape | Climb only when |
| --- | --- | --- |
| 1 | A single call with a good prompt | The model lacks facts, or needs actions or exact computation |
| 2 | Augmented model (retrieval, tools, memory) | The task has distinct stages or input types one prompt handles poorly |
| 3 | Workflow (chaining, routing, parallelization, evaluator-optimizer) | The subtasks cannot be predicted from the input in advance |
| 4 | Orchestrator-workers | Workers need their own multi-step tool loops and separate context |
| 5 | Autonomous agent or multi-agent system | This is the top rung: justify it with value, measured results and controls |

Justify every rung with an evaluation result, not a demo. If a single augmented call meets the target from Chapter 1, a workflow adds delay and cost for no gain. If a workflow meets it, an agent adds only variance. A government office classifying grant applications into eight programs might find one call with program definitions already hits its accuracy target. The right move is to keep it, monitor it and stop climbing.

Real systems combine shapes, and that is fine. The member-services assistant uses routing at intake, a chained retrieve-then-answer path and a human handoff. A retailer might chain product copy through a rule check, then translate into four languages in parallel. Name each shape in the design document. A system described only as "the agent" is hard to test, explain or debug.

## Decompose the problem before you multiply agents

Teams often start by naming agents: a researcher, a writer, a reviewer. Then they look for work to give each one. The result is overlapping roles, blurry handoffs and no way to tell which agent caused a bad result. Reverse the order. Break the problem into subtasks first, and let the number of agents fall out of its structure.

A good subtask has a clear contract: you can describe its input and output in a few lines. It runs without constant chatter with its siblings. Its result can be checked on its own. It fits comfortably in one focused prompt and one context window, which is the amount of text a model can consider at once. And exactly one component owns it. A subtask that fails two of these tests is probably cut along the wrong line. Cuts known at design time belong in code; only cuts that depend on the input should be planned by a model.

### Multiple agents pay off on breadth, and they are expensive

Anthropic's multi-agent research system shows when several agents earn their keep. A lead agent plans the research and starts subagents, each with its own context, tools and instructions. They search different directions in parallel and return condensed findings for the lead to combine. On Anthropic's internal research evaluation, this setup beat a single agent by about 90 percent.

The price is steep. Multi-agent runs used roughly fifteen times the tokens of a chat interaction, and single agents about four times. On one benchmark, token usage alone explained 80 percent of the difference in performance. The lesson is that multiple agents are a way to spend more effort productively, across separate focused contexts. They are economical only when the task's value justifies that spend.

They fit breadth-first questions with independent directions, work that overflows one context and high-value tasks. They fit poorly when agents must share the same context, depend heavily on each other or coordinate in real time. Most coding has fewer truly parallel parts than research. A hospital that proposes separate agents for the history, medication and follow-up sections of a discharge summary has a misfit. Every section depends on the same clinical picture, so one call or a short chain with a medication check is better. A budget office assessing a bill's effect on thirty known programs is different. Code can fan out one call per program and combine the results, with no planning agent needed.

### If you do use several agents, manage them like a team

The lead agent's instructions are the most important artifact in the system. Early versions of Anthropic's research system gave subagents short, vague tasks, which caused duplicated work and gaps. Each delegation needs an objective, an output format, guidance on tools and sources, clear boundaries and a rule for when to stop. Effort needs explicit rules too. The early system once spawned 50 subagents for simple queries until the lead's instructions scaled effort to question difficulty.

Have workers return results, not transcripts. A subagent may read widely, then hand back a short, structured summary. For tables, code or data, it can save the full artifact and pass back a reference, so detail is not lost in retelling. Work that outlasts one context should keep its plan and progress outside the model. A feature list, a progress file and regular commits to version control let a fresh session pick up where the last one stopped.

## In practice

- Draw your system's four stages and name what happens at feedback today.
- For each model step, write down who decides the next step: your code or the model.
- Mark the rung each part of your design sits on, and the evidence that justified climbing there.
- Give every agent a step cap, a budget limit and a pause before irreversible actions.
- Rewrite one confusing tool so its arguments make the common mistake impossible.
- Before adding a second agent, ask whether the work is truly parallel and worth many times the tokens.
- Turn last week's worst production failure into a test case that runs on every change.

## Remember

> **Start with the simplest shape that meets the target, and add structure or autonomy only when evidence shows it helps.**
>
> - Design input, processing, output and feedback; feedback is the one teams forget.
> - Workflows follow your code; agents choose their own next step.
> - An agent needs ground truth, stopping rules, bounded tools and human checkpoints.
> - Decompose first; the number of agents follows from the problem's structure.
