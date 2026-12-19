# Chapter 9. Bring People Along

*A Claude system succeeds or fails in front of people: sponsors, approvers, users and the team that inherits it. Find their constraints early, make trade-offs visible, promise only what you can measure and hand over a system others can run. Most projects that stall do so for social reasons, not technical ones.*

A freight forwarder with offices in four countries wanted an assistant to answer customer questions about delayed shipments. The sponsor's brief was two lines: it must be instant, and it must never be wrong. The team interviewed the sponsor and the desk supervisors, then spent eight weeks on an impressive demo.

In week nine, the data protection officer saw the design for the first time. Customer records from two offices could not be processed where the team had assumed, and the platform choice reopened. At launch, the assistant beat the old manual lookup easily. Its first visible mistake still reached the sponsor within a day. Nobody had shown her what a typical error looked like, so one bad answer felt like proof that nothing worked.

Six months later, the contractor moved on. The operations team inherited the code, but not the prompt history, the test cases or any record of why the assistant could not touch bookings. Then a notice arrived that the underlying model would be retired, and nobody could say whether its replacement would behave the same.

None of these failures was technical. Every one was about people.

## Find the constraint that kills the design in week one

Discovery is a short, structured investigation before design begins. Its job is to find the constraint that would kill the design, cheaply. Found in week one, that constraint costs a conversation; found after launch, it costs a rebuild. Chapter 1 covers the verdict on whether to build; this chapter covers the people side.

### Map people by what they can stop

An org chart tells you who reports to whom. It does not tell you who can stop the project. For each person or group, capture three things: what they decide, what they need and what they can veto.

Most missed stakeholders are not hostile; they were simply never asked. A privacy officer who must approve a new data flow can block go-live with one email. Legal and compliance belong in every AI discovery, even for tools that look internal. One benefits agency learned in week eight that its letters were legal notices with wording fixed by statute. Free-form drafting became template filling, and one early interview would have saved the rework.

Listen hardest to frontline staff and customers. They have little influence but high exposure, and are most often right about failure modes.

### Watch the work, not the description of it

Never design from a description of the current process. Sit with the people who do the work and watch. Descriptions omit the workarounds and side spreadsheets that make the process function.

The exceptions are the real process. If 15 percent of cases take 60 percent of the effort, the design must handle them or route them elsewhere on purpose. Ask every operator what made their last hard case hard, and what they check that is not in the procedure.

A property insurer automating claims intake found that staff quietly checked a second system for earlier claims at the same address. That check appeared in no procedure, yet it caught staged-loss fraud. Without the walkthrough, the new system would have removed a fraud control nobody had written down.

### Read the data yourself

A data owner's description is not an audit. Fifty randomly drawn documents will teach you more than ten hours of interviews. Look for scanned pages, conflicting versions and fields that are empty more often than anyone admits.

The asset most often missing is ground truth: past cases with a recorded correct outcome. Without it nobody can measure accuracy, and a system you cannot evaluate is a system you cannot defend.

### Ask for every constraint, and record who said it

Constraints are rarely volunteered. Ask for each category directly, and write down who stated each one and on what authority.

Three deserve extra care. Rules about where data may be processed and how long it may be kept can decide the platform before any design choice. A cost ceiling means nothing without a volume forecast, because a design affordable at pilot scale may be unaffordable at full rollout.

And "it must be real-time" is not a constraint until you know what the response gates. A fraud check holding a card payment has fractions of a second; a summary read that afternoon can take minutes. Moving a requirement from synchronous to asynchronous can open up larger models and cheaper batch processing.

## Show the options you rejected, and write down why you chose

Sound designs get reversed when security learns of a data flow late, or an executive expected certainty and got a probability. The cure is to state the options, the trade-off and the decision, out loud and in writing.

### Present real alternatives, including one with no model

A recommendation without alternatives looks like a preference. An options analysis shows your design beat real competitors on stated criteria, and lets stakeholders argue with the weighting rather than with you.

List two to four genuine options and score each against the same criteria, with evidence. Always include a simple or non-AI baseline; sometimes it wins. One software company compared better help-center search, retrieval plus a single Claude call, and an agent that could read customer accounts. It chose the middle option, with the agent as a later phase. The record said the choice would change if account-specific questions grew past a set share of volume. That is a measurable trigger, not a vague promise to revisit.

### Keep decision records where the next team will look

An architecture decision record, or ADR, is a short document that captures one significant decision: its context, the alternatives and the consequences. In AI systems many choices look arbitrary a year later. Why a mid-tier model? Why is this tool read-only?

Write one when a decision is costly to reverse, contested or likely to puzzle a future maintainer. Pattern, model routing, tool scope, human review points, data handling and release gates are typical candidates. Keep records short, numbered, dated and stored with the system. Never edit an accepted record to reverse it; write a new one that supersedes it, so the history survives.

### Translate the same trade-off for each audience

The trade-off is the same; the language is not, because each audience decides something different.

| Audience | What they decide | Lead with | Avoid |
| --- | --- | --- | --- |
| Executives | Fund, scale, accept risk | Outcome range against baseline, cost at volume, risk and the decision you need | Model names, token counts, architecture diagrams |
| Security | Approve architecture and access | Data flows, the identity used at each hop, tool permissions | Presenting "the model is instructed not to" as a control |
| Legal and compliance | Approve go-live, accept obligations | Who is accountable, where humans review, what is recorded and kept | Accuracy claims without a stated method |
| Engineering and operations | Build, run and support it | Interfaces, failure modes, service targets, on-call burden | "The model handles it" |

For executives, give ranges and translate quality into consequences. "About 8 in 100 answers need correction; every answer cites a source, and customers can reach a person in one click" carries risk and mitigation together. For legal, the accountable party must be a named human role, never "the AI".

## Turn absolutes into targets you can measure and meet

Stakeholders ask for "100 percent accurate", "instant" or "always available". These phrases express a real need in the wrong units. Find the need and restate it as something that can be measured and met.

| Vague ask | Underlying need | Measurable target |
| --- | --- | --- |
| "100% accurate" | Errors must not reach customers or cause harm | A quality threshold on a held-out test set, plus a review step that catches remaining errors |
| "Instant" | Users should not feel they are waiting | Time to first words and time to full response, at the median and the slow tail, measured at the user's screen |
| "Always available" | Work must not stop during an outage | A monthly availability target, plus a defined fallback that keeps work moving |
| "No hallucinations" | Answers must be trustworthy | A groundedness rate checked against sources, required citations, and refusal when sources are missing |
| "Cheap" | Cost must fit the budget | A cost-per-transaction ceiling at forecast peak volume |

### Answer "perfect" with a baseline and a design

Never answer "100 percent accurate" with a flat "impossible". Answer with today's human error rate and a system design. Suppose reviewers find errors in about 4 percent of manual entries today. The new system targets high field accuracy on a test set and routes low-confidence fields to a reviewer. The net error rate should fall below today's, because accuracy belongs to the whole system, not just the model.

### State speed as percentiles, measured where users feel it

Averages hide the experience that generates complaints. State targets at the median and at a high percentile, such as p95: the time within which 95 percent of requests finish. Measure at the user's screen, so retrieval, tool calls and network time are included. For streamed text, separate time to first words from time to complete; streaming makes a long answer feel quick.

### Promise only what your dependencies and contracts support

Your system cannot be more available than its critical dependencies combined. Build fallbacks, such as a degraded mode, a queue or a manual path, before promising a high target.

Keep three terms straight. A service level indicator (SLI) is the measurement. A service level objective (SLO) is your internal target for it. A service level agreement (SLA) is an external commitment, usually with penalties. Set the SLA looser than the SLO to leave margin, and never pass on a provider uptime figure you have not contracted for.

### Add quality and escalation to the service level

A Claude system also needs quality targets, because it can be fast, available and wrong. Grade a regular sample of real traffic, such as weekly, against an agreed floor. Escalation belongs in the service level too: when the system hands off, how fast a person picks up and what context travels along. A four-hour pickup does not rescue a two-minute chat.

## Prepare people for a system that is right most of the time

People assume a working system gives the same correct result every time, so they treat every error as a defect. Set expectations before launch, not after the first visible mistake.

### Show real failures before launch

Before go-live, show stakeholders a representative sample of outputs, including the wrong ones. Explain how the design catches or contains each kind of error. A sponsor who has seen ten real failures and their mitigations will not panic at the eleventh.

Express quality as a distribution, not a single number. "Of 500 test cases, 91 percent were fully correct, 6 percent had minor issues and 3 percent had errors that review caught." That prepares people for variation far better than one accuracy figure.

### Report consistency, not just capability

"Solves the task in at least one of three tries 95 percent of the time" sounds strong. "Solves it on all three tries 80 percent of the time" is what a customer-facing operation actually experiences. Report the consistency figure.

### Agree change rules before the first change

Agree in advance which changes need approval, such as a model upgrade or a new tool. A small prompt fix that passes the test suite may not. Publish a short change log for business owners.

### Close the feedback loop on a schedule

A feedback loop has four parts: collect signals, triage them, act and report back. A loop that never reports back trains users to stop giving feedback. Hold a short review on a fixed cadence, every two weeks in early operation, with the business owner and a frontline representative.

Turn every confirmed failure into a test case. When stakeholders disagree about quality, move the argument into the evaluation set, or eval set: the graded examples that define good output. Ask them for good and bad answers and agree the grading rubric together.

A retail chain's marketing chief once saw an assistant recommend an out-of-stock item and asked whether it worked at all. The weekly report named stale inventory data as the top failure. A live stock check replaced the nightly index, and confidence returned because the fix was visible and measured.

## Hand over a system someone else can run and upgrade

A Claude system is finished when a team that did not build it can operate, change and upgrade it safely.

### Hand over the behavior, not just the code

A Claude system's behavior lives in prompts, model versions, search indexes, tool descriptions and the eval suite, not just in code. A team that receives only the repository receives only part of the system.

A complete handoff package has eight parts. They are an architecture overview, decision records, a release registry, the eval suite, alert runbooks, known limitations, named escalation paths and a model lifecycle plan.

Three parts deserve emphasis. The registry should name the exact model version that was tested, never a family name or moving alias, so any incident can be reproduced. The rollback runbook, which restores the last known good release, should be written first and rehearsed. And the limitations list should state each weakness, how often it occurs and how it is contained. Hidden limitations do not disappear; users simply find them at the worst moment.

### Make handoff a period, not a meeting

A single walkthrough does not transfer operational skill. The receiving team should shadow, then operate while observed, then operate alone with a support window. One city's contractor-built permits assistant changed hands over four weeks, with a rollback drill and a simulated stale-index failure. To sign off, the city team had to ship one prompt fix through the test gate unaided. Demonstrated capability, not a document checklist, is the bar.

### Plan model upgrades before the notice arrives

Models have a lifecycle of their own. Anthropic describes four states: active, legacy, deprecated and retired. A deprecated model still works but has a replacement and a retirement date; a retired model no longer answers. Anthropic gives at least 60 days' notice before retiring a publicly released model. Partner cloud platforms set their own schedules, so track the one you actually deploy on. The cadence is real: Claude Sonnet 4.5 was announced for retirement on September 30, 2026 and stopped answering on the Claude API on November 30, and Claude Opus 4.5, announced November 23, retires on January 22, 2027.

Sixty days is enough for a planned migration and tight for an unplanned one. So evaluate each new model when it is released, not when the old one is deprecated. A migration is more than swapping a model name. Find every service that uses the old model, run the suites on the replacement and check for removed settings. Then compare cost and speed, and roll out in stages. One lending platform found a third service its records had missed, and its existing tests let all three move weeks early.

## In practice

- List everyone who can veto go-live, and book a short conversation with each one this week.
- Pull fifty random real inputs and read them before the next design meeting.
- Next to each constraint in your plan, write who stated it and on what authority.
- Write one decision record for the most contested choice on your current project.
- Rewrite any "100 percent", "instant" or "always" requirement as a metric, baseline, target and owner.
- Show your sponsor ten real failures and how each one is caught or contained.
- Check that your release record names the exact model version, the prompt version and a rollback target.

## Remember

> **Say the constraints, trade-offs and failure rates out loud and early, so the people who fund, approve, use and run the system are never surprised.**
>
> - The missing stakeholder is usually the one with the veto.
> - Show the options you rejected, including one with no model.
> - Turn every absolute into a measurable target plus a containment plan.
> - Behavior lives in prompts, models and evals, not just code; hand all of it over.
