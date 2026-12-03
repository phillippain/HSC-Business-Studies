# HSC Business Studies Question Bank

Every question from the NSW HSC Business Studies papers, 2012–2026, tagged to the syllabus.

- **Browse** by ticking any mix of topics, sections and syllabus dot points, or switch to the Directive or Skills tab. Turn question types on and off (multiple choice, short answer, business report, extended response), show only calculations or questions with a table, graph or diagram, and filter by year and marks.
- **Select** questions with tick boxes (Select all, Clear ticks, Hide selected) or pull a Random question from the current selection.
- **Answers and marking guidelines** for every question.
- **Worksheet builder**: pick questions, then download a Word file or a printable page, or print directly.
- **Quiz mode**: multiple-choice practice marked against NESA's answer key.

## Contents

| Path | What it is |
|---|---|
| `index.html` | The whole site (page, styles, script). |
| `data.json` | 408 questions, one per line: text, marks, tags, verbs, answers, marking guidelines. |
| `img/` | 95 stimulus images (tables, graphs, diagrams, statements) cropped from the papers. |
| `vendor/docx.js` | The `docx` library (v8.5.0, MIT) used for Word export. |
| `tools/` | Scripts that rebuild `data.json` and `img/` from the NESA PDFs. |

## Publishing

The site is static. Serve the repository root (for example with GitHub Pages from the `main` branch). To preview locally:

```
python3 -m http.server 8000
```

then open http://localhost:8000. Opening `index.html` directly from disk will not work, because the page fetches `data.json`.

## Adding a new year

1. Put the PDFs in `tools/papers/` (not committed), named `YYYY-hsc-business-studies.pdf` and `YYYY-hsc-business-studies-mg.pdf`. All earlier years must be there too; the build regenerates everything.
2. In `tools/tags.py`, add the year to `MC` (20 dot-point codes, one per multiple-choice question) and to `W` (one entry per written part, e.g. `21a O4f`). Codes are defined in `TAX` in the same file.
3. Run `tools/build.sh`. It needs poppler (`pdftotext`) and Python 3 with `pymupdf`, `pillow` and `numpy`.
4. Check the printed summary: 20 multiple-choice questions and 20 answers for the year, Section II totalling 40 marks, and no "MARKS" or "topic disagreements" lines.
5. Look at the new images in `img/`. Questions that need an image are detected automatically; force or suppress one in the short override lists in `tools/build2.py`.

Known special cases are written into `tools/build2.py`: answer keys where NESA accepted two answers, 2023 Q20 (flagged by NESA and kept out of quiz mode), and the 2024 Q24 part structure.

## Scope and tagging

- 2012 was the first HSC examined on the current (2010) syllabus, so earlier papers are excluded.
- Topic tags follow NESA's mapping grids. Dot-point and directive-verb tags are teacher-added, not NESA's.
- Skills (ratios, statements, case study and so on) and the Calculations switch are derived by rule in `tools/prep.py` from tags, verbs and wording.
- Questions that range across a whole syllabus section are tagged to the section, and appear under each dot point in it.

## Copyright

Examination questions and marking guidelines © NSW Education Standards Authority for and on behalf of the Crown in right of the State of New South Wales.
