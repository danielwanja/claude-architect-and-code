# The Claude Code Checklist on One Page

Keep this page next to your keyboard. Appendix A has the full checklist.

**Set up once**

1. Commands in `CLAUDE.md`, including one test file. Nothing Claude can read in the code.
2. Area rules in `.claude/rules/`; procedures in Skills.
3. Committed settings: allow the loop, ask before push, deny secrets and deploys.
4. A `Stop` hook that runs your fastest check.
5. Sandbox on for anything security-sensitive.

**Every task**

6. `/clear` between tasks.
7. Plan mode for unfamiliar code; skip the plan for one-sentence diffs.
8. Name the files, limits, edge cases and the command that proves done.
9. Hand over files, screenshots and errors; say "be ambitious" when you mean it.
10. Bug? Failing test first.
11. Watch the first minute; `Esc` early.
12. Two failed corrections, then `/clear` and a better prompt.
13. Small steps; commit each green one.
14. Evidence, not claims.

**Before merge**

15. Fresh-context review; a reviewer agent against the spec; skip style.
16. Read test diffs first.
17. A human merges.

**Unattended**

18. Done defined, a self-check, limited reach.
19. A turn or budget cap (on `-p`).
20. A person signs off.
