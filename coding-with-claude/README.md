# Coding with Claude: A Developer's Playbook

*From typing code to directing it.* Version 2.1, December 2026. 107 pages.

How to work with Claude Code on real software: the loop you're steering, the explore, plan, build, verify, commit workflow, the context Claude can't see on its own, checks it can run, and rules it can't bend. Then five playbooks (a feature as one slice, an API you don't own, an API contract you design, a legacy migration, a whole app in one long run) and how to take it to a team and CI. Every chapter ends with a checklist you can apply to your own repo. One running example, Acme Expenses, shows each step on a TypeScript, React and Firebase stack.

- **Read it:** [PDF](downloads/Coding-with-Claude-A-Developers-Playbook-v2.1.pdf) · [EPUB](downloads/Coding-with-Claude-A-Developers-Playbook-v2.1.epub)
- **Cheat sheet:** [the playbook on two pages](downloads/Coding-with-Claude-Cheat-Sheet-v2.1.pdf) (PDF, US Letter); source in `cheat-sheet/`
- **Code:** [github.com/danielwanja/acme-expenses](https://github.com/danielwanja/acme-expenses), one tagged commit per chapter (`ch01-03`, `ch02`, `ch04` … `ch12`, plus `ch06-slice` and the Chapter 4 exercise branch `exercise/ch04-receipt-bug`)
- **Sources:** [REFERENCES.md](REFERENCES.md), as of November 3, 2026, updated December 19, 2026
- **Story behind it:** [n-so.com/blog/coding-with-claude-a-developers-playbook](https://n-so.com/blog/coding-with-claude-a-developers-playbook/)
- **Start with the why:** [Architecting with Claude: The Principles](../architecting-with-claude/)

## Contents

- **Part I, Working With Claude Code:** 1 Understand the Loop You're Steering · 2 Explore, Plan, Build, Verify, Commit · 3 Tell Claude What It Can't See · 4 Give Claude a Check It Can Run · 5 Enforce What Can't Have Exceptions
- **Part II, The Playbooks:** 6 Ship a Feature as One Slice · 7 Integrate an API You Don't Own · 8 Design the Contract, Then Let Claude Build to It · 9 Modernize Legacy Code Without Changing What It Does · 10 Ship the Whole Pie
- **Part III, Working as a Team:** 11 Review What Claude Writes · 12 Scale It to the Team and CI
- **Appendices:** A The Claude Code Checklist · B Prompt Recipes · C Starter Templates · D Slice Spec and Long-Run Brief Templates · E Quick Reference · Glossary · the checklist on one page

## Versions

| Version | Date | Changes |
| --- | --- | --- |
| 2.1 | Dec 2026 | Refreshed against the December 2026 docs: Claude Ship, `/ship` and `/steward`, `/eval-builder` and the new `/code-review` defaults (Chapters 11 and 12); the Fable tier (Chapters 1 and 10); plan mode, auto memory and sandbox updates (Chapters 2, 3 and 5); "oracle" renamed "reference"; Appendix E re-checked; REFERENCES links fixed, with a "Published since" table and Academy courses |
| 2.0 | Nov 2026 | Rewritten around how to use Claude Code, not the app's code: twelve chapters in three parts, at most one short block of app code per chapter, a "Checklist for your repo" in every chapter, and a Claude Code checklist (Appendix A) that works on any project. Starter templates, prompt recipes and a quick reference. Companion repo re-cut to the new chapter order |
| 1.3 | Nov 2026 | Chapter 5 uses well-maintained libraries (ky, TanStack Query) instead of a hand-written HTTP client; "House libraries" in CLAUDE.md, enforced by lint and review |
| 1.2 | Nov 2026 | New Chapter 10, Ship the Whole Pie: whole apps and migrations in one long run, steered by a written brief, /goal and caps; Appendix E brief template; Review and Safety and Scale become Chapters 11 and 12 |
| 1.1 | Nov 2026 | Aligned with Anthropic's rewritten best-practices page; $75 auto-approval rule; Stop hook, rule scopes and scheduled runs; fixes found while building the companion app |
| 1.0 | Nov 2026 | First release |

Build it yourself with `build/build.sh` (see the [main README](../README.md)). To regenerate the cheat sheet: `node cheat-sheet/export.js "$PWD/cheat-sheet/cheat-sheet.html" out`, with Playwright installed. It writes `out.pdf` and a PNG of each page.
