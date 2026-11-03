#!/usr/bin/env bash
# Build the PDF and EPUB from manuscript/*.md into dist/.
# Needs: pandoc 3, a TeX distribution with xelatex, and the fonts named in
# header.tex (TeX Gyre Pagella, Inter, DejaVu Sans Mono).
set -euo pipefail
BOOK="$(cd "$(dirname "$0")/.." && pwd)"
B="$BOOK/build"; M="$BOOK/manuscript"; OUT="$BOOK/dist"
NAME="Coding-with-Claude-A-Developers-Playbook"
mkdir -p "$OUT"
FILES=$(ls "$M"/*.md | sort)
sed "s#COVERPATH#$M/cover-pdf.jpg#" "$B/titlepage.tex" > "$OUT/titlepage.tex"
FROM=markdown+pipe_tables+autolink_bare_uris

pandoc "$B/metadata.yaml" $FILES --from $FROM --to epub3 \
  --toc --toc-depth=1 --split-level=1 \
  --epub-cover-image="$M/cover.jpg" --css "$B/epub.css" --lua-filter="$B/code.lua" \
  -o "$OUT/$NAME.epub"
echo "EPUB: $OUT/$NAME.epub"

pandoc "$B/metadata.yaml" $FILES --from $FROM --pdf-engine=xelatex \
  --top-level-division=chapter --toc -V toc-depth=0 \
  -H "$B/header.tex" --lua-filter="$B/code.lua" --include-before-body="$OUT/titlepage.tex" \
  -V title="" -V subtitle="" -V author="" -V date="" \
  -o "$OUT/$NAME.pdf"
echo "PDF:  $OUT/$NAME.pdf"
