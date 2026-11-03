# Chapter 10. Make the Team Faster, Safely

*An AI coding assistant can make every engineer faster. But if each one configures it alone, the team ends up with as many security postures as people. Treat the setup as shared infrastructure: decide where each rule lives, enforce what must never happen and pair every speed-up with a human checkpoint.*

A regional bank's digital team of eighty engineers adopted Claude Code, Anthropic's coding agent that reads code, runs commands and edits files. Six months later, an internal review found a patchwork. Several engineers had switched off approval prompts because clicking "yes" all day was tiring. The team's instruction file said "never modify the database migration files", yet the assistant edited them about once a week during refactors. Three unvetted tool servers, add-ons that link the assistant to outside systems, reached systems near production. Reviewers complained that AI-assisted changes arrived as sprawling diffs nobody could check.

The platform lead spent a week rearranging, not banning. Organization-wide policy blocked secret files and the riskiest modes on every machine. The migrations rule became an enforced deny rule. Shell commands ran inside a sandbox with approved network destinations, so prompts dropped sharply. An approved server catalog replaced the free-for-all, and large changes began with a human-approved plan.

Speed went up, and so did the bank's confidence in what the assistant was allowed to do.

## Treat the assistant's configuration as shared infrastructure

A team's setup is not one switch. It is five layers, each with a different owner and a different strength of enforcement. Most configuration mistakes come from confusing a layer that informs the model with one that constrains it.

| Layer | What it is | Who usually owns it | How strongly it holds |
| --- | --- | --- | --- |
| Instructions | Project instruction files such as CLAUDE.md, plus notes the assistant keeps | Team and individuals | Advisory: the model reads it as context |
| Policy | Settings, permission rules and permission modes | Platform team and repository owners | Enforced by the tool itself |
| Deterministic checks | Hooks: your code, run at fixed points | Platform or security team | Enforced: runs the same way every time |
| Isolation | The shell sandbox, containers, virtual machines | Security team | Enforced by the operating system |
| Capability | Tool servers, Skills, subagents, plugins | Teams, governed centrally | Scoped by configuration and allowlists |

### Know which settings win before you write a rule

Settings come from several scopes, and the scope decides who a setting reaches. The strongest is organization-managed policy, pushed by administrators to every machine or account. Below it come a one-off override at launch, then a developer's private project overrides. Next is the team's shared project settings, committed to the repository. Weakest are a developer's personal defaults.

Two refinements matter. Lists of rules merge across scopes, and a deny from any scope wins. And a repository cannot loosen your safety on its own. A cloned project cannot switch off your approval prompts, and the permissions it grants wait until you trust the folder. Its restrictions apply immediately. Restrictions are safe early; grants need consent.

The practical rule follows. Anything the whole organization must obey belongs in managed policy, not in a committed file any developer can edit. Team conventions go in shared project settings, personal taste in personal settings.

### The same configuration follows code into the pipeline

The assistant also runs without a human at the keyboard. Scripts, continuous integration (CI) pipelines and services built on the Claude Agent SDK reuse the same settings, hooks and Skills. One configuration can guard both the laptop and the pipeline.

That reuse has a sharp edge. A scripted run normally discovers the project's hooks and tool servers automatically, with no trust prompt. So any branch could add a hook that runs on the build machine. For untrusted branches, skip automatic discovery and pass the needed configuration explicitly. Grant the narrowest tool list, deny everything else and cap the number of turns. Credentials belong in the pipeline's secret store, never the repository.

## Inform with instructions; enforce with policy, hooks and the sandbox

Every team writes standing instructions for the assistant: build commands, conventions, architecture notes. That file is valuable. It is also only advice.

### Instruction files are context, not control

Claude Code reads CLAUDE.md files at the start of each session as context. The documentation is explicit that they are not enforced configuration. Keep each file short; the guidance targets under 200 lines, because long files reduce adherence. Contradictions are worse than silence, since the model may follow either. Large repositories can scope rule files to paths, so a rule about migrations loads only when the assistant touches migrations.

Here is the test that matters most. If breaking an instruction would be an incident, it cannot live only in the instruction file. Enforce it with a permission rule, a hook or the sandbox, and keep the sentence in CLAUDE.md as the explanation.

### Permissions check deny, then ask, then allow

Permission rules name a tool and, optionally, a command, path or destination. Each rule says allow, ask or deny. They are evaluated in a fixed order: deny first, then ask, then allow. The first match in that order decides, and a more specific rule does not change it. A narrow allow cannot carve an exception out of a broad deny, and a personal deny blocks a project allow.

A permission mode sets the session's baseline. The everyday mode asks before each new kind of action. A planning mode can read and explore but not edit source files. A locked-down mode denies anything that would prompt, which suits pipelines. A bypass mode skips prompts almost entirely and belongs only inside isolated containers. Administrators can switch off risky modes centrally, beyond users' reach.

One caveat is easy to miss. Shell rules match the text of a command, not its intent. A rule blocking a download tool by name misses the same program called by full path or wrapped in another shell. A shell deny list is a convenience, not a security boundary.

### Hooks turn non-negotiables into code

Hooks are your own code, run at fixed points in the assistant's lifecycle. Examples include before a tool runs, after it runs, when a session starts and when the assistant tries to finish. Because they are code, they behave the same way every time. Reach for them whenever a requirement says "guarantee", "always" or "regardless of what the model decides".

Typical uses are formatting every file after an edit, rejecting writes to protected paths and refusing to finish until tests pass. A blocking hook stops an action even when an allow rule matches, but it can never loosen a deny or ask rule. Hooks tighten policy; they cannot relax it.

Two cautions apply. A hook that times out does not block unless configured to fail closed. And a hook's output is treated as data, so write it as facts, not commands.

### Sandbox the shell to cut prompts without cutting safety

The sandbox is an operating-system boundary around the shell commands the assistant runs. It is off by default. Once on, writes are limited to the working folders, and network traffic must pass a list of allowed destinations that starts empty. Reads still cover most of the machine, so explicitly deny reads of credentials and other sensitive folders.

The payoff is fewer prompts without less safety. Sandboxed commands can run without approval, because the operating system already constrains them. That attacks approval fatigue, the habit of clicking "yes" to everything.

A hospital analytics group let scripts run freely inside the sandbox. Network access was limited to the package mirror and the data warehouse, and the credentials folder was unreadable. Prompts dropped, and the path for patient data to leave approved hosts closed.

The sandbox covers shell commands only. File and web tools follow permission rules, and hooks and local tool servers run with the user's full access. To put everything behind one boundary, run the assistant in a container or virtual machine. That is the only place a bypass mode is reasonable.

## Package know-how so it loads only when needed

Release procedures, review checklists and migration recipes bloat every session if pasted into the instruction file. Claude Code offers better containers, and each one loads into context differently.

A Skill is a folder holding a short description, instructions and supporting files. The assistant sees only the descriptions until a task matches one, then reads the body. This progressive disclosure keeps sessions lean. A Skill can also be marked so that only a human can trigger it, which suits deployments. A subagent is a helper with its own context window and its own tool limits. It returns only a summary, which keeps exploration noise out of the main session and lets a reviewer run with read-only tools. A plugin bundles Skills, subagents, hooks and tool servers into one installable, versioned unit.

Plugins and tool servers run code with the user's privileges, so their sources need governance.

### Govern tool servers from an approved catalog

Tool servers usually speak the Model Context Protocol (MCP), an open standard for connecting AI applications to tools and data. Each server gives the assistant new reach beyond the repository, so treat additions like any new integration.

Organizations choose how tight to be. Options run from a fixed set, through an approved catalog with everything else blocked, to a simple ban list. Three details recur. A denylist always wins. Approved entries should match a server's address or launch command, not its name, because anyone can choose a name. And unless the catalog is locked to managed sources, a user's own allowlist merges in and quietly broadens it. Usage telemetry shows which servers people call, so unused ones can be retired.

### Roll out policy first, then speed

Large rollouts fail predictably: no baseline policy, too many tool servers, a sprawling instruction file and no measurement. Stage it instead.

Start with a managed baseline: deny reads of secret files, disable bypass mode, export telemetry and publish the approved server list. Confirm the policy actually loaded on pilot machines. Then pilot with one or two teams using shared settings, a short instruction file and a few Skills. Package what works into an internal plugin source, and allow only that source. Expand, then automate last with the narrowest grants.

Measure the rollout like any other change. Track cycle time, review rework and defects that escape to production. Never count lines of code generated; volume is not value.

## Pair every acceleration with a checkpoint

Speed is only valuable if a human can still verify the result. Each AI-assisted workflow should therefore pair a speed-up with a point where a person checks the work.

| Workflow | Acceleration | Checkpoint |
| --- | --- | --- |
| Large change across many files | The assistant explores read-only and drafts a plan | A human approves the plan; the work lands in small, tested commits |
| New behavior | The assistant writes tests, then the code | Tests are reviewed first and protected from edits during implementation |
| Code review | A fresh session or read-only reviewer subagent checks the diff | A human approves the merge |
| Bulk migration | Parallel runs, each on its own branch and folder | Every branch must pass its own tests |

### Plan, approve, then execute

For changes beyond a few files, start in planning mode. The assistant reads and proposes; a person approves before any file changes. Then execute in small commits gated by tests. One sprawling diff becomes a reviewed design plus several diffs a reviewer can actually read.

### Let tests constrain the code

The assistant works better when it can check its own work, so give it a command that proves success. For new behavior, ask for failing tests first, review them, then ask for the implementation. Watch for an agent that edits tests to make them pass. A deny rule on the approved test files closes that gap.

### Separate the writer from the reviewer

A model reviewing its own change in the same session inherits its own assumptions. Use a fresh session or a reviewer subagent with read-only tools and a checklist Skill. In a pipeline, a review step can post findings on the pull request. Humans still own the merge.

### Parallelize on separate branches

Two agents in one working copy collide. Give each parallel session its own branch and folder, known as a worktree. A software company moving sixty services to a new billing library did this. A Skill held the recipe, and a job launched one scripted run per service, each in its own worktree. A pull request opened only when that service's tests passed.

Across all of these, keep context clean. Delegate broad searches to subagents, and clear the session between unrelated tasks.

## Debug one layer at a time, and turn every incident into a test

The same discipline applies when a production Claude system misbehaves. Chapter 7 covers the tracing; this is the loop the operating team runs.

### Reproduce from the trace, not from memory

Start with a captured failing interaction. It should include the model version and settings, the exact prompt and its version, and the retrieved documents. It should also hold every tool call and result, and why the response stopped. If you cannot replay the exact request, you are guessing. Redact personal data before traces leave production, including before pasting them into a coding assistant.

### Isolate the layer before you fix anything

Most failures live in one of five layers, each with a recognizable symptom. Stale or irrelevant sources point to retrieval. Correct sources but an ignored instruction point to prompt assembly. Loops and wrong arguments point to tools. A quality shift after an upgrade points to the model or its settings. Timeouts and cut-off answers point to orchestration.

Vary one layer while holding the others fixed. The most useful single test is the gold-context replay: feed the correct documents in by hand. If the answer is now right, retrieval is at fault. If it is still wrong, look at the prompt, the tools or the model.

### Fix the smallest thing that explains the failure

Fix only the guilty layer: re-index, correct a tool description, restore a dropped instruction. Avoid fixes that mask the cause. A larger model will not repair a broken index; it will only make the wrong answer more expensive. Change one thing, then replay.

### Make the incident permanent in the test suite

Add the failing case and its expected behavior to the regression suite. That is the set of tests every prompt, model, retrieval or tool change must pass before it ships, as Chapter 6 describes. An incident that does not become a test will come back. Then confirm in production that the alerting metric returned to normal, and record the root cause in the runbook.

An insurance claims assistant once quoted the wrong deductible after a document refresh, with the model unchanged. Its failing traces showed text from a superseded policy, and a gold-context replay with the current one was correct. A re-index plus an effective-date filter fixed it, and the traces joined the regression suite. Claude Code helped summarize sanitized logs, but a human made the root-cause call.

## In practice

- On three developer machines, check which settings sources actually load, and confirm managed policy is among them.
- Find every "never" in your instruction files and back each one with a deny rule, hook or sandbox setting.
- Turn on the shell sandbox for one pilot team, with a short list of allowed network destinations.
- Replace any tool-server allowlist that matches by name with one that matches address or launch command.
- Move the longest occasional procedure out of CLAUDE.md and into a Skill.
- Start your next multi-file change in planning mode and approve the plan before any edits.
- Take last month's worst production incident and add it to the regression suite.

## Remember

> **Configure the team, not just the tool: instructions inform, only policy, hooks and isolation enforce, and every speed-up needs a human checkpoint.**
>
> - If breaking a rule would be an incident, it cannot live only in CLAUDE.md.
> - Deny beats ask beats allow, and organization policy beats every other scope.
> - Sandbox the shell to cut prompts without cutting safety.
> - Debug one layer at a time; every incident becomes a regression test.
