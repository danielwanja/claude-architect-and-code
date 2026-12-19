# Appendix E. Quick Reference

The chapters teach ideas that last; this page holds the labels, limits and defaults that change between releases. Each row names the docs page to check.

Checked against the Claude Code docs at code.claude.com on December 19, 2026. When this page and the docs disagree, trust the docs, and run `claude --version` to see what you have.

| What | Current value | Docs page |
| --- | --- | --- |
| `Shift+Tab` cycle | Manual, `acceptEdits`, plan, then the optional modes (bypass first, auto last); from auto, the first press goes to Manual | Permission modes |
| Default model and effort | The Opus tier at `medium` effort; `/model` and `/effort` show your options | Model configuration |
| Plan approval choices | "Yes, and use auto mode", "Yes, manually approve edits", "No, keep planning"; the wording varies when auto mode is unavailable | Permission modes |
| Auto-mode fallback | Asks you again after 3 blocks in a row or 20 in total | Permission modes |
| `Stop` hook block cap | 8 blocks in a row with no tool call between them; `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises it | Hooks guide |
| MCP output | Warning at 10,000 tokens; cap at 25,000 (`MAX_MCP_OUTPUT_TOKENS`) | MCP |
| `/goal` | Condition up to 4,000 characters; an active goal is restored on resume, with its counters reset | Goal |
| `/batch` | Splits a change into 5 to 30 units, each in its own worktree | Commands |
| `/loop` | Minimum interval 1 minute; a recurring loop expires after 30 days | Scheduled tasks |
| Cloud scheduled tasks | Research preview; minimum interval 1 hour; needs a claude.ai login | Routines |
| Prompt cache | About 1 hour on a subscription; 5 minutes on an API key, cloud provider or usage credits, and for subagents | Best practices |
| Idle compaction | On the 1-hour cache, an idle session past about 200K tokens is compacted shortly before the cache expires | Best practices |
| Settings precedence | Managed, then command-line `--settings`, then local project, then shared project, then user | Settings |
| `CLAUDE.md` size | Under 200 lines per file; imports nest up to 4 hops | Memory |
| `/code-review` defaults | On the newest models below `max` effort, hides nits and pre-existing bugs; `--include-nits`, `--include-pre-existing` | Local code review |
| Claude Ship | Team and Enterprise on GitHub; Code Review generally available, PR Steward and Claude Approvals in public beta | Claude Ship |
| `SKILL.md` size | Under 500 lines; move reference material to supporting files | Skills |

Re-check every row before each printing, and update the date above.
