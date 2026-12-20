"""Append one blank page to a PDF (in place) so it has an even page count."""
import sys
from pypdf import PdfReader, PdfWriter

path = sys.argv[1]
r = PdfReader(path)
w = PdfWriter(clone_from=r)
box = r.pages[-1].mediabox
w.add_blank_page(width=box.width, height=box.height)
with open(path, "wb") as f:
    w.write(f)
