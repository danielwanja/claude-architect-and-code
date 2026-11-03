# How these books were made

Both books were written with Claude, in conversation with the author, over a few days in October and November 2026. This page describes the process so you can judge the books, and reuse the approach.

## The pipeline

1. **Start from a real question.** *The Principles* began with "what happens behind the scenes when an AI coding conversion just works?" *Coding with Claude* began with "what would a developer need to do this repeatably on a team?"
2. **Research before writing.** For each book, Claude read Anthropic's official documentation and engineering articles and wrote dated fact sheets: every command, setting and recommendation with its source URL, plus a list of things it could not confirm. Writers could use only facts from those sheets. The sources are listed in each book's `REFERENCES.md`.
3. **A brief and an outline.** One short brief set the voice (plain English, short sentences), the hard rules (no invented commands, no version numbers, paraphrase rather than copy) and a fixed chapter template. The outline gave each chapter its scope and a word budget.
4. **Drafting in parallel.** Several Claude sessions each drafted a few chapters from the same brief, outline and fact sheets.
5. **Independent fact-checking.** Separate Claude sessions, which hadn't written the chapters, checked every product claim against the live documentation and every code snippet against current library docs, and fixed what was wrong.
6. **Build the code the book describes.** For *Coding with Claude*, Claude then built the [acme-expenses](https://github.com/danielwanja/acme-expenses) app from the book's own snippets, one commit per chapter, running the typecheck, lint, unit tests and build at every step. That surfaced about twenty bugs in the book's code, which went back into the manuscript.
7. **Run it for real.** The author ran the emulator and browser tests on his own Mac, which found problems no sandbox could (macOS AirPlay Receiver holding port 5000, emulators left running between test runs).
8. **Typeset.** Pandoc and XeLaTeX turn the Markdown into the PDF; pandoc also makes the EPUB. The build scripts are in each book's `build/` folder.

## What the process caught

- **Docs move fast.** On the day *Coding with Claude* v1.0 was finished, Anthropic's Claude Code best-practices page was rewritten. Version 1.1 followed the same evening. That is why the references are dated and the books avoid version numbers.
- **Writing code from a book finds the book's bugs.** Building the app from the manuscript's snippets was the most effective review step.
- **A fresh reviewer beats self-review.** The fact-checkers found errors the writers had read past.
- **The author's read catches what the pipeline can't.** In v1.2, Chapter 5 had readers hand-write an HTTP client with its own retry loop and cache. The fact-checkers had checked that the code was correct. It took the author to point out it was the wrong advice, because good libraries already do this. Version 1.3 has Claude research the libraries first, and records the choice in CLAUDE.md.
- **A book can drift toward its example.** By v1.3, *Coding with Claude* spent more pages walking through the app's generated code than teaching how to work with Claude Code. The author asked for a review in a fresh session, with no memory of the drafts, against one question: does each chapter teach the process? Its plan became version 2.0: twelve chapters, little app code, a checklist that works on any repo, and the companion repository re-cut, tag by tag, to the new order.

## What a human did

The author chose the topics, the audience, the running example and its business rules, reviewed drafts, made the editorial calls (what to cut, what to rename, what to leave open), ran the tests on real hardware, and decided what to publish.
