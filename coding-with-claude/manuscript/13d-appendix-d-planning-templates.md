# Appendix D. Slice Spec and Long-Run Brief Templates

A slice spec plans one user outcome (Chapter 6); a brief plans a long run (Chapter 10). Acme's filled-in versions are in the companion repo.

## Slice spec

Save one spec per slice as `docs/slices/<name>.md`, before the first prompt. If it doesn't fit on one screen, the slice is probably two.

```markdown
# Slice: <short name>

## Outcome
<One sentence from the user's point of view.>

## Acceptance criteria
- Given <state>, when <action>, then <result>.
- Edge cases: limits, empty input, wrong role, errors.

## Layers touched
- [ ] Data   - [ ] Access rules   - [ ] Shared logic (schemas, rules)
- [ ] API    - [ ] Client and UI  - [ ] Contract and docs

## Changes per layer
Data, rules, API (method, path, shapes, errors, retries), or "None".

## UI states
Empty, loading, success, partial success, error, not allowed.

## Tests
Unit (boundaries), API (each error), access rules (allowed and
denied), end to end (the main flow).

## Out of scope
<What this slice won't do, even with time to spare.>
```

Use it in four steps:

1. Write the spec, or have Claude interview you and draft it. You own the final text.
2. Commit it before any code, so the reviewer can compare the diff with it.
3. In plan mode, send the "Plan a slice from its spec" recipe from Appendix B.
4. When it's done, tick each acceptance criterion in the PR description, beside its test.

"Out of scope" is the section that stops Claude, and you, from gold-plating.

## Long-run brief

Save one brief per run as `docs/briefs/<name>.md` on the run's branch, so builder and reviewer read the same file. Its sections answer the questions Anthropic's best-practices guide asks before a run goes unattended.

```markdown
# Brief: <short name>

## End state
<One line per screen, route or behavior that must exist.>
Reference: <designs, parity suite or reference implementation>.

## Validation
- <typecheck>, <lint> and <test commands> exit 0, output shown.
- <What must match the reference exactly, and how it's compared.>

## Scope limits
Out: <what this run must not build>.

## Guardrails
- Don't edit <files and folders>. Don't add dependencies.
- Invariants: <rules that must hold>.

## Cap and sign-off
Stop after <N> turns. Never push, deploy or touch main. Write
<report file>: what you built, what you assumed, what differs from
the reference. <Name> reviews it and lands it as slices.
```

Then set the goal as evidence, because its evaluator reads only the conversation:

```text
/goal <brief file> is built: every entry in <features file> is
"passes": true, shown by printing the file; every Validation command
exits 0 with its output shown; or stop after <N> turns
```

Use it in four steps:

1. Write the brief, then have a fresh session list the questions it leaves open.
2. Start the run in its own worktree with the "Start a long run from a brief" recipe (Appendix B). Read its plan and assumptions.
3. Set the goal and keep the `Stop` hook from Chapter 4. On `claude -p`, also cap turns or budget.
4. Grade the result with a fresh reviewer and the reference, then land it as slices, each with its own spec.
