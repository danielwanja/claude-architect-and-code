# Architecting and Coding with Claude

Two free books by [Daniel Wanja](https://n-so.com/) on building software with Claude, with their sources, build scripts, references and companion material.

| | Architect | Code |
| --- | --- | --- |
| **Book** | *Architecting with Claude: The Principles* | *Coding with Claude: A Developer's Playbook* |
| **For** | Architects, tech leads, product managers, consultants | Developers using Claude Code |
| **What it gives you** | Twelve principles for designing AI systems that work | How to steer Claude Code, plus playbooks: feature slices, APIs, legacy migration, whole-app runs, team rollout |
| **Version** | 1.3 (December 2026), 75 pages | 2.1 (December 2026), 107 pages |
| **Download** | [PDF](architecting-with-claude/downloads/Architecting-with-Claude-The-Principles-v1.3.pdf) · [EPUB](architecting-with-claude/downloads/Architecting-with-Claude-The-Principles-v1.3.epub) | [PDF](coding-with-claude/downloads/Coding-with-Claude-A-Developers-Playbook-v2.1.pdf) · [EPUB](coding-with-claude/downloads/Coding-with-Claude-A-Developers-Playbook-v2.1.epub) |
| **Also** | [Cheat sheet](architecting-with-claude/downloads/Architecting-with-Claude-Cheat-Sheet-v1.1.pdf) · [Slides](architecting-with-claude/downloads/Architecting-with-Claude-The-Principles-Slides-v1.1.pdf) · [Best practices](architecting-with-claude/downloads/Architecting-with-Claude-Best-Practices-v1.0.pdf) | [Cheat sheet](coding-with-claude/downloads/Coding-with-Claude-Cheat-Sheet-v2.1.pdf) · Code: [acme-expenses](https://github.com/danielwanja/acme-expenses), one tagged commit per chapter |
| **Blog post** | [Architecting with Claude: The Principles](https://n-so.com/blog/architecting-with-claude-the-principles/) | [Coding with Claude: A Developer's Playbook](https://n-so.com/blog/coding-with-claude-a-developers-playbook/) |
| **References** | [REFERENCES.md](architecting-with-claude/REFERENCES.md) (as of Oct 31, 2026; updated Dec 19, 2026) | [REFERENCES.md](coding-with-claude/REFERENCES.md) (as of Nov 3, 2026; updated Dec 19, 2026) |

Start with *The Principles* if you decide what gets built. Start with *Coding with Claude* if you build it. Each book stands on its own.

## What's in this repo

```
architecting-with-claude/
  downloads/      PDF and EPUB, cheat sheet, slides, best-practices guide
  manuscript/     the book's Markdown source and cover images
  build/          build script, pandoc metadata, LaTeX and EPUB styles, cover script
  cheat-sheet/    the one-page cheat sheet (HTML) and its PDF export script
  REFERENCES.md   the official pages the book was written against, dated
coding-with-claude/
  downloads/      PDF and EPUB, cheat sheet
  manuscript/     the book's Markdown source and cover images
  build/          build script, pandoc metadata, styles, Lua filter, cover script
  cheat-sheet/    the two-page cheat sheet (HTML) and its PDF export script
  REFERENCES.md   the official pages the book was written against, dated
docs/
  HOW-IT-WAS-MADE.md
```

The companion code for *Coding with Claude* lives in its own repository, [danielwanja/acme-expenses](https://github.com/danielwanja/acme-expenses), so its chapter tags stay clean.

## Build the books yourself

The PDFs and EPUBs are generated from the Markdown with [pandoc](https://pandoc.org) and XeLaTeX. You need pandoc 3, a TeX distribution with `xelatex` (for example TeX Live or MacTeX), and the fonts TeX Gyre Pagella, Inter and DejaVu Sans Mono.

```bash
./architecting-with-claude/build/build.sh   # writes architecting-with-claude/dist/
./coding-with-claude/build/build.sh         # writes coding-with-claude/dist/
```

To regenerate a cover: `python3 build/make_cover.py manuscript/cover.jpg` (and `manuscript/cover-pdf.jpg 1700 2200` for the PDF cover), with Pillow installed. Set `INTER_DIR` if your Inter fonts live somewhere else.

To regenerate the cheat sheet PDF: `node cheat-sheet/export.js "$PWD/cheat-sheet/cheat-sheet.html" out` from `architecting-with-claude/`, with Playwright installed. It writes `out.pdf` and `out.png`.

## How current is this?

Both books were written against Anthropic's documentation and engineering articles as they stood on the dates above. Claude and Claude Code change quickly: commands get renamed, defaults change, and advice gets retired. The books avoid version numbers and prices for that reason, and each `REFERENCES.md` is dated so you can tell how old the sources are. When a page and a book disagree, the page wins.

Found something out of date or wrong? Open an issue or a pull request.

## How these books were made

With Claude, start to finish: research against the official docs, drafting, fact-checking, typesetting and the companion code. [docs/HOW-IT-WAS-MADE.md](docs/HOW-IT-WAS-MADE.md) describes the process.

## License

- **Books, cheat sheet, slides and other content:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE). Share and adapt them, with credit to Daniel Wanja and a link to this repository.
- **Build scripts and code in this repository:** [MIT](LICENSE-CODE).
- The companion app [acme-expenses](https://github.com/danielwanja/acme-expenses) is MIT licensed.

Independent work, not affiliated with, endorsed by, or reviewed by Anthropic. "Claude" and "Claude Code" are trademarks of Anthropic, PBC, used here for description only.
