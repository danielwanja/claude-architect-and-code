# Print edition (Lulu, US Letter paperback)

Builds a print-ready interior PDF and a wraparound cover PDF for each book, for
ordering personal copies from Lulu (no ISBN, not for sale). The published PDFs
and EPUBs in `*/downloads/` are not touched.

```bash
print/build.sh      # writes print/dist/ (git-ignored)
```

Needs what `build/build.sh` needs, plus Python 3 with Pillow, pypdf and
reportlab, and `pdfinfo` (poppler-utils).

## What differs from the published PDF

- Pages are 8.75 x 11.25 in: US Letter plus the 0.125 in bleed Lulu wants on every side.
  Margins below are measured from the trim.
- Two-sided layout with a gutter (inside margin 1 in / 1.1 in, outside 0.8 in / 0.9 in).
  Lulu asks for at least 0.625 in inside for 61-150 pages.
- Parts and chapters open on right-hand pages; blank left pages carry no header.
- A typeset title page replaces the full-bleed cover image.
- Links print in body colour; a link's URL is written out as a footnote, or in place
  when the link text already is the URL.
- Padded to an even page count.

## Cover

`make_print_cover.py` redraws the front from the same design as `build/make_cover.py`
at 300 PPI, adds a back cover from the book's `metadata.yaml` description, and sizes
the spine with Lulu's formula for standard paper: `pages / 444 + 0.06` in, plus
0.125 in bleed all round. Spine text only above 80 pages (Lulu's rule). The lower
right of the back is left clear in case Lulu prints a barcode there.

Check the size Lulu shows under *Design > Upload your cover > Requirements*
against the one the script prints. If Lulu's page count differs, rebuild the
cover with `python3 print/make_print_cover.py <book-dir> <pages> out.pdf`.
