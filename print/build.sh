#!/usr/bin/env bash
# Print edition (Lulu, US Letter 8.5x11 paperback) for both books.
# Builds into print/dist/: <Book>-print-interior.pdf and <Book>-print-cover.pdf.
# Same manuscripts and styling as the published PDFs, with: two-sided layout and
# a gutter, chapters and parts opening on right-hand pages, a typeset title page
# instead of the full-bleed cover image, and URLs written out (footnotes) for paper.
# Needs what build/build.sh needs, plus Python 3 with Pillow, pypdf and reportlab, and pdfinfo (poppler-utils).
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$P")"; OUT="$P/dist"
mkdir -p "$OUT"
FROM=markdown+pipe_tables+autolink_bare_uris

build() { # book-dir name filters inner outer topbottom
  local book="$ROOT/$1" name="$2" filters="$3" inner="$4" outer="$5" tb="$6"
  local tp="$OUT/$name-print-titlepage.tex"
  # Title page (recto) replaces the cover image; keep the book's copyright page (verso).
  python3 "$P/titlepage.py" "$book/build/metadata.yaml" "$book/build/titlepage.tex" > "$tp"
  pandoc "$book/build/metadata.yaml" $(ls "$book"/manuscript/*.md | sort) --from $FROM \
    --pdf-engine=xelatex --top-level-division=chapter --toc -V toc-depth=0 \
    -H "$book/build/header.tex" -H "$P/header-print.tex" $filters \
    --lua-filter="$P/print-links.lua" --include-before-body="$tp" \
    -V title="" -V subtitle="" -V author="" -V date="" \
    -V classoption=twoside -V classoption=openright \
    -V geometry="paperwidth=8.5in" -V geometry="paperheight=11in" \
    -V geometry="inner=$inner" -V geometry="outer=$outer" \
    -V geometry="top=$tb" -V geometry="bottom=$tb" \
    -o "$OUT/$name-print-interior.pdf"
  rm -f "$tp"
  # Lulu prints on both sides: pad to an even page count.
  local pages; pages=$(pdfinfo "$OUT/$name-print-interior.pdf" | awk '/^Pages:/{print $2}')
  if (( pages % 2 )); then
    python3 "$P/pad_even.py" "$OUT/$name-print-interior.pdf"
    pages=$((pages + 1))
  fi
  python3 "$P/make_print_cover.py" "$1" "$pages" "$OUT/$name-print-cover.pdf"
  echo "$name: $pages pages"
}

build coding-with-claude "Coding-with-Claude-A-Developers-Playbook" \
  "--lua-filter=$ROOT/coding-with-claude/build/code.lua" 1in 0.8in 0.9in
build architecting-with-claude "Architecting-with-Claude-The-Principles" "" 1.1in 0.9in 1in
