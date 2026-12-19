# Appendix B. Prompt Recipes

Each recipe is a starting point. Replace the placeholders in angle brackets with your own files, commands and finish line. Most work best in plan mode (Chapter 2). The phases match Appendix A, and the chapter named with each recipe shows it on Acme Expenses. For more, the official [prompt library](https://code.claude.com/docs/en/prompt-library) collects copy-paste prompts by task and role; these recipes are the ones this book's process leans on.

## Understand

### Explore before you change anything

Use it on day one, or before any change in unfamiliar code (Chapter 1).

```text
# Prompt
Read <file> and the tests next to it. Don't change anything yet.
Tell me how <behavior> is decided today, which functions it calls,
and which tests cover it. List anything that surprised you.
```

## Plan

### Plan a change

Use it for anything you can't describe as a one-sentence diff (Chapter 2).

```text
# Prompt
Plan this change: <change, in one or two sentences>. Don't edit files.
List every file you'd touch and why, the tests you'd add first, the
order of the steps and the command that proves each one. Ask me about
anything unclear.
```

### Interview me for a spec

Use it when the idea is still fuzzy (Chapter 2). Build from the spec in a fresh session.

```text
# Prompt
I want <feature>. Interview me, one question at a time, until you
could fill in every section of <spec template>. Then write <spec file>.
Don't plan or write code yet.
```

### Plan a slice from its spec

Use it with the slice spec template in Appendix D (Chapter 6).

```text
# Prompt
Read <spec file>. Plan the slice bottom-up, one layer per step. For
each step, name the files and the tests that prove it works. Flag
anything in the spec that is ambiguous before you plan further.
```

### Find every place a rule is assumed

Use it before you change a rule, constant or status that many places rely on (Chapter 6).

```text
# Prompt
Find every place that assumes <current rule>: code, access rules,
tests, fixtures, emails, exports, docs and contracts. Report each as
file:line with one sentence on what it assumes. Don't change anything.
```

### Let the compiler find the callers

Use it right after the rule's impact search, in a typed codebase (Chapter 6).

```text
# Prompt
Change the signature of <function> to <new signature>. Don't fix any
caller yet. Run <typecheck command> and list every error it reports
as file:line. Then wait for me.
```

## Build

### Be specific

Use it whenever a prompt could be read two ways (Chapter 2). Not this:

```text
# Prompt
Add <feature> to <area>.
```

But this:

```text
# Prompt
In <file>, <exact change>. Use <shared helper or rule> rather than
new logic. Don't change <thing to leave alone>. Cover <edge case 1>
and <edge case 2> in tests. Done means <test command> and
<typecheck command> pass. Paste both outputs.
```

### Reproduce a bug before you fix it

Use it for any bug you can describe (Chapter 4).

```text
# Prompt
<Symptom> happens when <steps>. Look at <area>. First write a test
that reproduces it, run it, and show me it failing. Then fix the code
without editing that test, and paste the output of <test command>.
```

### Write failing tests, then implement

Use it when the tests are the spec (Chapter 4). First, the tests:

```text
# Prompt
Write tests for <rule> in <file>. Use a table of cases, including
<boundary value> and just either side of it. Run them and show me
that they fail. Don't write the implementation.
```

Review, commit and lock the tests. Then:

```text
# Prompt
Implement <rule> so the tests you wrote pass. Don't edit any test
file. Run <test command> and <typecheck command> and show the output.
If a test looks wrong, stop and tell me instead of changing it.
```

## Verify

### Find the cases before you write the tests

Use it before testing any rule with boundaries (Chapter 4).

```text
# Prompt
List the boundary cases for <function> before writing any test:
zero, empty, limits, rounding, unknown values, wrong role. For each,
say what the rule should do, or ask me.
```

### Pin legacy behavior with characterization tests

Use it before you change code whose behavior is the spec (Chapter 4).

```text
# Prompt
Write characterization tests for <endpoint or function>. Record what
it returns today for <input 1>, <input 2> and <input 3>. Assert the
current behavior, even where it looks wrong, and flag odd cases in a
comment.
```

## Review

### Review a branch against its spec

Use it in a fresh session, never the one that wrote the code (Chapter 11).

```text
# Prompt
Use a subagent to review this branch against main and <spec file>.
Don't edit anything. Check every requirement is implemented, every
listed edge case has a test, and <checklist file> holds. Give file,
line, evidence and severity. List every changed expected value.
Report only gaps that affect correctness. Skip style.
```

### Write the pull request description

Use it when the change is done and verified (Chapter 2).

```text
# Prompt
Write the PR description for this branch. Start with the user outcome
in one sentence. Then list what changed per layer, how you verified it
(commands and results), what is out of scope, and what a reviewer
should read first. Keep it under 300 words.
```

## Hand off

### Turn a repeated correction into a rule

Use it when you've corrected Claude twice on the same point (Chapter 3).

```text
# Prompt
Twice now you <mistake>. Propose one line for CLAUDE.md that would
have prevented it, and say whether a hook or a lint rule would
enforce it better. Don't edit any file yet.
```

### Hand off a long session

Use it before `/clear`, or when you stop for the day (Chapter 3).

```text
# Prompt
Write <progress file> for whoever continues this work: the goal, what
is done and verified, what is in progress, the next three steps, the
decisions we made and why, and the commands to run.
```

### Start a long run from a brief

Use it as the first turn of a long run, in a fresh worktree (Chapter 10). Set the `/goal` only after you've read the answer.

```text
# Prompt
Read <brief file> and everything it points to. Don't write code yet.
Write <features file> with one entry per behavior, all "passes":
false. Then give me your plan in ten lines and every assumption the
brief doesn't settle. Stop there and wait for me.
```
