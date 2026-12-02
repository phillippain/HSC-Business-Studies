#!/usr/bin/env bash
# Rebuilds data.json and img/ from the NESA PDFs. Run from the tools/ folder.
# Needs: poppler (pdftotext), Python 3 with pymupdf, pillow, numpy.
# Put the PDFs in tools/papers/ named:
#   YYYY-hsc-business-studies.pdf      (exam paper)
#   YYYY-hsc-business-studies-mg.pdf   (marking guidelines)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p txt img
for f in papers/*.pdf; do pdftotext -layout "$f" "txt/$(basename "$f" .pdf).txt"; done
python3 parse.py     # raw.json: questions split out of each paper
python3 build1.py    # q1.json, grid.json: cleaned text, parts, NESA mapping grids
python3 build2.py    # data.json: tags (tags.py), verbs, answers, stimulus flags
python3 crop.py      # img/: stimulus images cropped from the PDFs
python3 mg.py        # mg.json: marking guidelines per question part
python3 prep.py      # ../data.json, ../img/, and refreshes TAX/LINKS in ../index.html
