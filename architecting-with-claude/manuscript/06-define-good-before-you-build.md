# Chapter 6. Define "Good" Before You Build

*An AI feature without written success criteria has no definition of done. Every prompt edit becomes a matter of taste, every demo looks fine, and regressions ship unseen. Decide what "working" means as numbers, test cases and graders before anyone tunes a prompt. Then improve the system one measured change at a time.*

A SaaS company rebuilt the support assistant inside its billing product. After a month of prompt work, the product manager declared version two a clear improvement. She had a folder of screenshots to prove it. The head of support disagreed. His team had a folder of screenshots too, showing customers who were told the wrong refund window.

Both folders were real. Neither settled anything. Each side had chosen its examples, and nobody could say how often either kind of answer happened. The release review turned into an argument about anecdotes.

The fix took a week, and none of it was prompt work. The two leads agreed on what the assistant must do: resolve billing questions correctly, never state a refund policy that differs from the published one, hand off to a human when an account is in dispute, and answer within a few seconds. They collected 400 real questions with expert-written answers and set a threshold for each criterion. They also wrote cases where the right move was to hand off, not answer.

Version two beat version one on accuracy. It also failed the refund rule in nine cases. The team fixed those, re-ran the set and shipped. The argument never came back, because the question was no longer "do you like it?" but "does it pass?"

## Turn "accurate and fast" into a contract

An evaluation, or eval, is a repeatable test of a system's behaviour against defined cases and criteria. Anthropic's guidance describes the work as a loop: draft a prompt, test it against cases, refine it, then confirm on held-out cases you never tuned on. The criteria come first because they are what the loop optimizes toward.

Good criteria are specific, measurable, achievable and relevant. "Good performance" is not specific. "Accurate claim routing" is a start. A target is achievable when it rests on a baseline, a prior experiment or expert judgment, not on hope. It is relevant when it reflects what users and the business actually need.

A usable criterion names four things: a metric, a threshold, a dataset and a grader. "Routing accuracy of at least 90% on a frozen set of 1,500 de-identified claims, checked by code" is a contract. "It should be accurate and fast" is a wish. Put the contract somewhere a release pipeline can read it, so a change that fails any line fails the release.

Cover five families of metric: accuracy, latency, cost, safety and security. Each has its own pitfalls.

**Accuracy is a family, not one number.** Classification needs precision and recall per class, because a single average hides a weak minority class. Extraction needs field-level scores, since nine correct fields and one wrong total may still be a failure. Generated prose needs groundedness: is every claim supported by the source? Agents need outcome checks. Did the refund record get created with the right amount? Grade the final state the agent produced, not the exact path it took.

**Weight errors by consequence.** In a healthcare intake assistant, labelling a refill request as "billing" is an inconvenience. Labelling chest pain as "routine" is a patient-safety event. A system with 96% accuracy and two severe misses is worse than one with 93% and none. Gate severe errors separately from the average.

**Latency and cost are distributions, measured per task.** Report latency as percentiles. The 95th percentile, or p95, is the time that 95% of requests beat. A comfortable average can hide a slow tail that drives every complaint. Measure cost per completed task, including retries, agent turns and failed attempts, because the business pays for those too.

**Safety and security are proven with attacks, not assurances.** Safety has two sides: the rate of harmful outputs and the rate of wrongly refused legitimate requests. Tune only on the first and the system drifts toward refusing everything. Security metrics come from adversarial tests. How often do instructions planted in a retrieved document change the agent's behaviour? How often does it attempt a tool call outside its role?

**Decide how many tries count.** Outputs vary from run to run. A measure called pass@k asks whether at least one of k attempts succeeded, which suits a coding assistant whose output a person reviews. A measure called pass^k asks whether all k succeeded, which a customer-facing agent needs. At 75% success per attempt, the chance that three attempts all succeed is only about 42%.

## Build the test set from four sources, and keep a copy you never tune on

One pile of examples cannot answer every question. Build the evaluation set from four sources, label each case with its source, and report results by slice.

The **golden set** is the trusted core: representative inputs labelled by domain experts, with disagreements resolved and the set versioned like code. It should mirror real traffic. If 80% of a returns assistant's questions are "where is my order," the golden set should look like that.

**Edge cases** probe known weak spots: irrelevant or empty input, very long input, poor or hostile input, and ambiguous cases where even humans disagree. Add domain edges, such as multi-currency statements for a bank. Report them beside the headline score, not inside it, or the number swings with how many you happened to write.

**Adversarial cases** test whether the system fails safely: jailbreak attempts, hidden instructions in documents, attempts to extract other users' data. Track this slice as a gate. One successful data leak blocks release even if every other case passes.

**Production samples** keep the set honest, because real users ask things nobody imagined. Sample on a schedule, oversample thumbs-downs and escalations, and scrub personal information before anything enters the eval store.

Claude can generate synthetic cases from a seed set, which is an efficient way to reach hundreds. Generated cases tend to resemble each other, though, and their labels can be too easy. Use generation for breadth and humans for truth. Never let the same model write the case, the answer and the grade without a person checking somewhere in that chain.

Two more habits matter. Include should-not cases, where the right move is to not call a tool, to ask a clarifying question or to hand off. One-sided tests produce one-sided behaviour: test only cases that reward searching and the agent searches for everything. And split the data. Prompts overfit just as models do, so keep a development set for iteration and a frozen held-out set for release decisions. For agents, 20 to 50 tasks drawn from real failures are a good place to start, because early changes tend to have large effects.

## Use the cheapest grader you can trust

There are three ways to grade an output. Each has a clear place.

| Grader | Strengths | Weaknesses | Best for |
| --- | --- | --- | --- |
| Code checks | Fast, cheap, objective, repeatable | Brittle to valid variation; no nuance | Labels, schemas, numbers, database state, latency, cost |
| Model as judge | Flexible, scalable, handles nuance | Varies run to run; costs tokens; must be calibrated | Tone, groundedness, completeness, rubric adherence |
| Human review | Highest quality; handles ambiguity | Slow and expensive | Golden labels, calibrating judges, the ambiguous tail |

Use code whenever the right answer is checkable: exact match on a label, a pattern check on a policy number, a schema check on structured output, a database query on what an agent did. Because code is deterministic, a change in score reflects a change in the system.

A model judge, meaning a second model call that grades the first, is only as good as its instructions. Write a detailed rubric with hard rules that force an automatic fail. Ask for a constrained verdict, such as pass or fail or a score from 1 to 5, not free prose. Let the judge reason before it scores. Prefer a different model from the one that produced the answer.

Judges have predictable biases. In side-by-side comparisons, one position tends to win, so judge both orders and count only consistent wins. Longer answers tend to score higher, so penalize padding in the rubric. A model tends to favour its own style, so use a different one as judge. Scores drift toward the generous end of a scale, so anchor each level with examples. Calibrate before you scale: have humans grade a few hundred outputs, run the judge on the same sample and measure agreement. Recalibrate whenever the judge, the rubric or the system under test changes.

Humans do three jobs best: writing golden labels, calibrating judges and settling cases automation cannot. Anthropic's advice to avoid human grading where possible is about scale, not value. Humans set the standard; machines apply it at volume.

Layer the methods from cheapest to most expensive. A fintech team drafting dispute letters ran code checks first, for template, account number and forbidden phrases. A calibrated judge then scored tone and legal completeness. A compliance reviewer read every judge failure, a random sample of passes and anything mentioning regulatory terms. Most failures stopped at the cheap layer, and humans saw the hard cases.

### Graduate passing tests into a regression suite

Capability evals ask what the system can do, and should start with a low pass rate so the team has something to climb. Regression evals ask whether it still does what it used to, and should sit near 100%. When a capability eval saturates, move its cases into the regression suite and write harder ones.

Every diagnosed incident becomes a regression case before the fix ships. Run the suite on every change that touches behaviour: prompts, model versions, retrieval settings, chunking, tool definitions. A team that tests only prompt edits will miss the regression caused by a new reranker.

Then read the transcripts. Scores tell you that something changed; transcripts tell you why. Anthropic's engineering team reports a benchmark score that rose from 42% to 95% once grading bugs and ambiguous task specifications were fixed. The model had not changed. The test had been wrong. A 0% pass rate across many trials usually means a broken task or grader, not an incapable system.

## Change one thing, and size the test before you believe it

Improvement follows a simple loop. Find the most common or most costly failure. Form a hypothesis about its cause. Make one change. Compare it against a frozen baseline on the same cases. Keep it only if it helps without breaking anything else.

Start with error analysis. A logistics company tagged 120 failures in its shipment-exception assistant by the layer that failed. Forty-five were retrieval misses, where the right carrier policy never reached the prompt. Thirty were formatting failures in the output sent to dispatch. Only fifteen looked like reasoning errors. The team had planned a model upgrade, which would have addressed one failure in eight at best.

Change one variable at a time: prompt, retrieval, model, model settings or tools. Bundle a new prompt, a new model and a new retriever, and nobody knows which change helped or which one quietly hurt. When bundling is unavoidable, run an ablation afterwards: revert each change separately offline and see which carried the gain. Log every experiment's hypothesis, change, dataset version and result.

Then move from cheap evidence to expensive evidence. An **offline eval** runs the candidate on the fixed set, at no risk to users. A **shadow test** sends real requests to both systems but shows users only the current one, which reveals behaviour on real inputs. If the candidate can act, such as booking appointments or issuing refunds, stub its side effects, or the shadow is not a shadow. A **canary** exposes a small slice of real traffic. An **A/B test** randomly splits users between versions to measure outcomes they feel, such as resolution or conversion. Assign by user or session, choose the primary metric in advance, and set guardrail thresholds for cost and escalations.

### Small samples cannot carry big claims

Every score is uncertain, because eval sets are samples and outputs vary. At an 80% pass rate, 50 cases give a margin of error of about 11 points either way. At 400 cases it is about 4 points. Margins shrink with the square root of the sample, so halving the margin takes four times the cases. Detecting a gain from 80% to 85% takes roughly 900 cases per variant.

Offline, run both variants on the same cases and report the disagreements. "B fixed 31 cases A failed and broke 9 that A passed" shows regressions a net gain would hide. Decide the sample size before looking, because stopping a test the moment it looks good inflates false wins. If you try twenty variants and ship the best, confirm it on fresh data first.

## Find the failing layer before you fix it

Wrong answers have several causes with overlapping symptoms. Diagnosis means isolating one layer at a time while holding the others fixed.

| Failure | Typical symptom | Isolating test | Typical fix |
| --- | --- | --- | --- |
| Prompt failure | Ignored rules, wrong format, inconsistent behaviour | Freeze the context; vary only the instructions | Clearer instructions, examples, structured output |
| Hallucination | Confident claims absent from the context sent | Check each claim against the actual context | Permission to say "unknown," quote first, citations |
| Retrieval failure | Wrong answers because the right passage never arrived | Inject the known-good passage by hand | Fix chunking, filters, ranking or freshness |
| Model mismatch | Fails on one tier, passes on another with the same inputs | Change only the model or effort level | Change tier, effort or routing |

Work from the cheapest explanation to the most expensive. First, check what changed recently: deploys, prompt versions, index refreshes, upstream data. Second, read the full request the model received, not just the answer. Many apparent model errors vanish once someone sees a truncated context or an empty template field. Then check retrieval, the prompt, grounding and the model, in that order. Last, check the evaluation itself, because sometimes the system is fine and the grader is wrong.

A pharmacy benefits assistant began telling members that certain drugs needed prior authorization when they did not. The first instinct was hallucination. The change log showed a formulary update that week, and traces showed chunks from last year's formulary, never removed from the index. Injecting the current page fixed the answers. The fix lived in the indexing pipeline, and the failing cases joined the regression suite. A model upgrade would have cost more and left the stale documents in place.

Rule out retrieval and prompt causes before upgrading the model. And when successive changes stop moving the metric beyond its margin of error, stop tweaking. The system has reached the limit of its design. Step back to architecture: better retrieval, splitting the task, a verification pass, or routing hard cases to a stronger tier.

## In practice

- Rewrite one vague goal as a metric, a threshold, a dataset and a grader.
- Collect 50 real inputs with expert answers and freeze them as a held-out set.
- Add should-not cases where the right move is to hand off, ask or decline.
- Replace any judge you can with a code check; calibrate the rest against human labels.
- Turn your last three production incidents into regression cases.
- Tag twenty recent failures by layer before choosing the next fix.
- Report your next comparison as cases fixed and cases broken, with the sample size.

## Remember

> **Write down what "good" means as metrics, cases and graders before you build, then change one thing at a time and measure it.**
>
> - Every criterion needs a metric, a threshold, a dataset and a grader.
> - Code where you can, a calibrated judge where you must, humans to set the standard.
> - Fifty cases cannot prove a four-point gain.
> - Find the failing layer before you upgrade the model.
