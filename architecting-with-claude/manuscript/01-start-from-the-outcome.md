# Chapter 1. Start from the Outcome, Not the Model

*Every AI system worth building exists to change a business result. Decide which result, for whom and by how much before you think about models, prompts or agents. Teams that skip this step build impressive systems that nobody can measure, justify or keep funded.*

The chief executive of a regional property insurer came back from a conference with a clear instruction: put AI into claims. Within a month, an eager team had a chat assistant running on the most capable model they could get. It summarized claim files, answered questions about policy wording and drafted letters. The demo drew applause.

Three months later, the finance director asked a simple question. What had changed? Nobody could say. The team had never measured how long claims took before the pilot. Adjusters used the assistant on some claims and ignored it on others. Some drafts saved time; others needed so much correction that adjusters stopped opening them. The only hard number anyone had was the monthly model bill.

The project was rescued by starting again, smaller. The architect picked one process, first notice of loss, and one unit of work: a single new claim submission with its attachments. A two-week sample showed a median of 26 minutes per claim and a 7 percent rework rate. The target became under 8 minutes, with rework no higher. Every later choice, from which steps used Claude to where adjusters signed off, was judged against those two numbers.

## A use case is a person, a unit of work and a number that must move

Stakeholders rarely arrive with a problem. They arrive with a wish: "an AI assistant for claims" or "something to help our analysts." Your first job is to turn the wish into a statement you can design against. That statement names who does the work, what one piece of work looks like, and which number should change.

A short, fixed set of questions does most of this. Any question you cannot answer becomes your first discovery task. Chapter 9 covers how to run discovery well.

- **Actor.** Who does this work today? Not "our team," but "forty tier-one adjusters across two shifts."
- **Unit of work.** What is one instance of the task? One claim submission, one support ticket, one product listing.
- **Artifact.** What does the actor produce? A routing decision, a draft letter, a set of extracted fields.
- **Baseline.** How long, how costly and how accurate is the work today?
- **Target.** Which number must change, and by how much?
- **Error cost.** What happens when the output is wrong?
- **Constraints.** What cannot change? Personal data stays in-region; a person signs every denial.

Two of these do the heaviest lifting. The unit of work sets the grain of the whole system. It decides what one request is, what one test case is, and what one line on the cost report is. The error cost decides how much checking and human review you need. That often shapes the design more than the choice of model does.

Then compress the answers into one sentence an executive can repeat. A useful form is: "For [actor], when [unit of work] arrives, produce [artifact] so that [metric] moves from [baseline] to [target], without violating [constraint]." An online retailer might write: "For merchandising editors, when a supplier adds a product, produce a draft listing in brand voice, cutting time-to-live from five days to one, without publishing unreviewed safety claims." That one sentence already implies a pipeline, a review step and a hard rule. If your sentence feels awkward, the problem is usually still a wish.

## Not every step needs a language model

An architect earns trust by saying "you don't need Claude for this part." Most business processes mix several kinds of work. Some steps follow written rules. Some are arithmetic or lookups. Only some need real judgment over messy input.

Language models earn their place where the input is unstructured, the judgment is fuzzy but checkable, and the output is language or structure drawn from language. Free-text narratives, scanned forms, emails and a long tail of unusual cases point toward Claude. Clean structured fields, exact formulas, a small stable set of cases and outputs that must be perfect point toward conventional software. A premium calculated from published rate tables is deterministic and audited. A rules engine does it exactly; a model would add cost, delay and error for nothing.

The answer is usually a hybrid. Return to the insurer's claim intake. Validating the policy number is a lookup, so code does it. Pulling the loss date, location and damage from the narrative and photos is messy reading, so Claude does it. Classifying the loss type is judgment, but it can be limited to a fixed list and checked. Applying coverage rules is code. Routing is code. Approving or denying coverage stays with an adjuster. Fraud flags combine both: rules catch known patterns, and Claude notes oddities in the story.

Notice what is missing: a single "claims agent" that does everything. The model appears in three of seven steps, and each of those has a defined input, a defined output and a check. That structure makes the system cheaper, faster and testable from the first day. Chapter 2 turns a labeled list of steps like this into a system shape.

### Verify it or contain it

One rule keeps hybrids safe. If a step's output cannot be verified, its blast radius must be contained. Verification can be a format check, a cross-check against a calculation, a citation check or a human sign-off. Containment means the output is advisory, reversible or low-stakes. A design where unverified model output directly triggers an irreversible action is a design flaw, not a model problem.

### Be willing to say "not yet" or "no"

Asking whether a task needs a model leads to a broader question: should this be built at all? Treat every early investigation as ending in a written verdict, and allow yourself the full range. An architect who can only say "yes" is not giving a verdict.

| Verdict | When it applies | What you hand over |
| --- | --- | --- |
| Go | Data, constraints and success criteria line up; a trial on real inputs looks promising | Problem statement, success criteria, first design |
| Go with conditions | Feasible once named conditions are met | Each condition with an owner and a date |
| Not yet | A prerequisite is missing, most often labeled outcomes, data access or legal approval | A plan to close the gap, then reassess |
| Not with LLMs | The task is deterministic, exact or a lookup | A recommendation for rules, search or conventional code |
| No | Value does not justify cost or risk, or a hard constraint cannot be met | A written rationale and what would change the answer |

"Not yet" is most often about ground truth: recorded correct outcomes to test against. A system you cannot evaluate is a system you cannot defend. "No, until we have 2,000 labeled cases" turns a rejection into a roadmap. Even "not with LLMs" rarely means no model anywhere. A model can turn a messy email into structured fields that a rules engine then prices, or explain a calculated result in plain language. The verdict should say which parts need a model and which do not.

Partial verdicts are common and useful. A payments company asked for an agent to approve refund disputes automatically, with "zero errors." Larger disputes carried regulatory reporting duties, and there was no reliable record of correct past outcomes. The verdict was "go with conditions" for a narrower job: Claude drafts a summary and a recommendation, and an analyst decides. Full automation was "not yet." The sponsor got value in the first quarter while the risky part waited for evidence.

## Every value pillar needs its own metric and baseline

Business cases for AI usually appeal to one of five value pillars. They are efficiency, transformation, productivity, cost and performance commitments, often written as service-level agreements (SLAs). These are not slide labels. Each implies a different metric, a different baseline to capture and different design levers. Mixing them up is a common way for good projects to be judged failures.

| Pillar | Business question | Measure it with | Common mismatch |
| --- | --- | --- | --- |
| Efficiency | Can the same work flow faster or with fewer touches? | Cycle time, touches per case, share handled with no person involved | Counting tokens saved instead of minutes saved |
| Transformation | Can we do something we could not do before? | Adoption of the new capability; newly served customers, languages or hours | Calling a speed-up a transformation |
| Productivity | Can each person produce more good work? | Output per person, with quality held constant | Counting drafts produced, not drafts accepted |
| Cost | Can the cost of each outcome fall? | Cost per resolved unit, including review and errors | Cutting per-call cost while review cost rises |
| Performance SLAs | Does it meet response, availability and quality commitments? | Latency percentiles, uptime, throughput, an accuracy floor | Promising accuracy with no way to measure it |

The right-hand column is where projects go wrong. A software company that wants round-the-clock help in twelve languages is pursuing transformation. If it measures only cost per ticket, it will reject good designs and accept bad ones.

### Capture the baseline before you build

A value claim without a "before" number cannot be proven. Measure the current state on the same unit of work you will measure afterward, using the same definitions. If the business has no baseline, the first deliverable is a measurement, not a model. A two-week sample of a couple of hundred cases is often enough. A measured human error rate has a second benefit. It stops comparisons with an imaginary human who never makes mistakes.

### Measure outcomes, not activity

Activity metrics are tempting because they are easy to collect: messages sent, drafts generated, tokens processed. A token is a small chunk of text; models read, write and bill in tokens. Outcome metrics are what the business actually pays for: claims closed, tickets resolved, listings published, analyst hours returned. Prefer metrics where a wrong answer counts against you. "Tickets resolved without reopening within seven days" punishes bad answers. "Tickets answered" rewards them.

## Name one primary pillar and make the others guardrails

No design maximizes all five pillars at once. Lower latency often costs accuracy or money. Higher accuracy often costs latency, through extra checking passes. Lower cost often means smaller models or delayed processing, which can hurt quality or speed. Pick one primary pillar and treat the others as limits with thresholds.

The phrase to use with stakeholders is "primary pillar plus guardrail thresholds." For example: "Our primary pillar is cost per resolved ticket. Guardrails: 95 percent of first responses arrive within ten seconds, and resolution accuracy is no worse than today." This turns a vague debate about trade-offs into a target you can test.

### Read the service commitment precisely

Performance commitments shape the design before any code exists. A response-time promise decides how many sequential model calls fit on the request path. An availability promise decides what fallbacks you need when the model is slow or unreachable. An accuracy promise decides what evaluation you must run continuously, not just at launch.

One costly habit is building everything as a live request-and-response service. If no person is waiting for the result, the work can usually be queued. Batch processing runs large volumes of requests asynchronously at half the standard price. Most batches finish within an hour, though one can take up to a day. That suits overnight document review or weekly catalog updates. It does not suit a chat window.

A card issuer wanted to cut dispute-handling costs while promising customers a decision within 48 hours. The two goals looked opposed until someone read the promise carefully. Forty-eight hours is a generous window, and overnight batch processing fits inside it. Routine disputes went to a cheaper batch path. High-value or ambiguous ones went to a faster path with a more capable model and an analyst. Both pillars were met because nobody assumed the promise meant "real time."

### Design the degraded mode up front

Every commitment needs an answer to one question: what happens when Claude is unavailable or unsure? Good answers name a concrete fallback. Route the case to a human queue, return a cached answer with a notice, or accept the request and process it later. A degraded mode that nobody designed becomes an outage. Write it down next to the commitment it protects.

## Price the resolved outcome, not the token

Business cases often fail because they price model calls and ignore everything else. The true cost of an outcome has three parts. The first is model and platform cost per attempt, multiplied by attempts per resolution. The second is human review time per unit, at the loaded cost of that time. The third is the rate of errors that slip through, multiplied by what each one costs.

Model spend is often not the biggest of the three. That explains several judgments that surprise newcomers. A cheaper model that doubles review time can raise the cost per outcome. A checking step that adds model spend can lower it, if it cuts escaped errors. A design that auto-approves more cases can look efficient while the error cost quietly grows. Before you pull any lever, ask which term dominates.

A hospital network shows how this plays out. It wanted Claude to draft prior-authorization appeal letters from clinical notes. Nurses spent most of an hour on each one. The primary pillar was productivity: more appeals per nurse, with approval rates held steady. Model cost per letter was tiny next to nurse time, so the architect did not chase the cheapest model. Budget went instead to retrieving each insurer's criteria and to a step linking every claim in the letter to its source note. Nurses could verify drafts much faster, which attacked the dominant term. The success metric became "nurse minutes per submitted appeal," with approval rate as the guardrail.

Notice that none of these first moves is "pick the most capable model." Model choice matters, and Chapter 3 covers it. But it follows from the pillar, the unit of work and the constraints. Starting from the model inverts the reasoning and usually overbuilds. Anthropic's own engineering guidance points the same way: find the simplest solution that works, and add complexity only when it demonstrably improves outcomes. The target number you wrote down at the start is how you will know. Chapter 6 turns that number into a test, and Chapter 7 covers the levers that drive cost down.

## In practice

- Pick one process and write down its actor, unit of work, artifact, baseline, target, error cost and constraints.
- Compress those answers into a one-sentence problem statement and read it to a sponsor.
- Label every step of the process as code, Claude, human, or Claude with human review.
- Find any step where unchecked model output triggers an irreversible action, and add a check or a gate.
- Measure the current process on a two-week sample before building anything.
- Replace one activity metric on your dashboard with an outcome metric that penalizes wrong answers.
- Write down the primary pillar, its guardrail thresholds and the fallback when Claude is unavailable.

## Remember

> **Decide which number must move, for whom and by how much, before you choose a model.**
>
> - A use case is an actor, a unit of work, a baseline, a target and an error cost.
> - Give code the rules and lookups; give Claude the messy judgment.
> - One primary pillar; every other pillar is a guardrail with a threshold.
> - Price the resolved outcome, including review and escaped errors, not the token.
