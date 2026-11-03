# The Twelve Principles

*Everything in this book comes down to twelve decisions an architect makes again and again. Keep this page close; each principle points back to the chapter that explains it.*

## Frame the problem

**1. Start from the outcome, not the model.** Name the number that must move, for whom and by how much, and measure today's baseline before you build. Pick one primary value pillar and treat the others as guardrails. *(Chapter 1)*

**2. Verify it or contain it.** Let code do rules, lookups and arithmetic, and let Claude do the messy judgment. Output nobody has checked must never trigger an irreversible action. *(Chapter 1)*

## Shape the system

**3. Use the simplest shape that works.** Climb the ladder only on evidence: a single call, then an augmented model, then a workflow, then an agent. Split work into subtasks with clear contracts before you add more agents. *(Chapter 2)*

**4. Fit the model with evidence, then spend context deliberately.** Choose the tier that passes your evals on the hardest common cases. Give it the smallest set of high-signal tokens, with stable content first so it can be cached. *(Chapter 3)*

**5. Grant the least capability, and authorize every hop.** Remove tools before you guard them. Enforce permissions in code at every step, and never let private data, untrusted content and an outbound channel meet in one agent. *(Chapter 4)*

**6. Send each question where its answer lives.** Text goes to a search index, totals to a query tool, current state to the system that owns it. Make every answer show its evidence. *(Chapter 5)*

## Prove it works

**7. Define "good" before you build.** Every criterion needs a metric, a threshold, a test set and a grader. Cover accuracy, latency, cost, safety and security, and gate severe errors on their own. *(Chapter 6)*

**8. Change one thing and measure it.** Move from offline evals to shadow traffic to a canary to an A/B test. Trust differences only when the sample is large enough to show them. *(Chapter 6)*

**9. Attack the dominant cost, and trace every hop.** Find the largest term in time or money before optimizing. Keep one trace per request, and watch quality beside cost and speed. *(Chapter 7)*

## Govern and hand over

**10. Enforce, don't request.** If the model ignored a rule, something else must still stop the harm. Route human review by stakes: automate the low, review the uncertain, and require approval for the irreversible. *(Chapter 8)*

**11. Say it out loud, and write it down.** Surface constraints, trade-offs and failure rates early. Turn vague demands into measurable targets, record decisions, and hand over a system someone else can run. *(Chapter 9)*

**12. Configure the team, not just the tool.** Shared settings, permissions and hooks enforce; instructions only inform. Every speed-up keeps a human checkpoint, and every bug fixed becomes a regression test. *(Chapter 10)*

## Where to go next

- **Official documentation:** the Claude Developer Platform docs at https://platform.claude.com/docs and the Claude Code docs at https://code.claude.com/docs.
- **Engineering guidance:** Anthropic's engineering articles at https://www.anthropic.com/engineering, especially "Building effective agents", "Effective context engineering for AI agents" and "Demystifying evals for AI agents".
- **Keep it close:** a one-page cheat sheet of these principles and the slides from the talk version are at https://n-so.com/blog/architecting-with-claude-the-principles/.
- **Build something.** The fastest way to own these principles is to apply them to one real problem: write the outcome, choose the shape, define "good", and measure.
