"""Print title page: a typeset title page (recto) in place of the full-bleed cover
image, followed by the book's own copyright page (verso) from build/titlepage.tex.

Usage: titlepage.py metadata.yaml titlepage.tex > print-titlepage.tex
"""
import re
import sys

meta = open(sys.argv[1], encoding="utf-8").read()
get = lambda k: re.search(rf'^{k}:\s*"(.*)"\s*$', meta, re.M).group(1)
series, main = [s.strip() for s in get("title").split(":", 1)]
tex = lambda s: s.replace("&", r"\&").replace("’", "'")

page = rf"""\begin{{titlepage}}
\raggedright\sffamily
\vspace*{{1.2in}}
{{\color{{clay}}\bfseries\Large {tex(series).upper()}\par}}
\vspace{{18pt}}
{{\color{{slate}}\bfseries\fontsize{{40}}{{46}}\selectfont {tex(main)}\par}}
\vspace{{18pt}}
{{\color{{gray}}\LARGE {tex(get("subtitle"))}\par}}
\vfill
{{\color{{clay}}\rule{{\linewidth}}{{1.5pt}}\par}}
\vspace{{10pt}}
{{\color{{slate}}\bfseries\Large {tex(get("author"))}\par}}
\vspace{{4pt}}
{{\color{{gray}}\large {tex(get("publisher"))}\par}}
\end{{titlepage}}
"""

rest = open(sys.argv[2], encoding="utf-8").read()
rest = re.sub(r"\\begin\{titlepage\}.*?\\end\{titlepage\}\n", "", rest, flags=re.S)
rest = rest.replace(r"\noindent Prepared with the assistance of Claude.",
                    r"\noindent Personal print edition (US Letter). Links are written out as footnotes."
                    "\\\\[6pt]\n" r"\noindent Prepared with the assistance of Claude.")
sys.stdout.write(page + rest)
