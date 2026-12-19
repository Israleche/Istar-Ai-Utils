---
name: latex-academic
description: 'Academic LaTeX: thesis and paper structure, BibTeX and biblatex, tables and figures, compile loops, common errors and fixes, markdown conversion, and the zero-install Overleaf route. Use when writing or debugging a .tex document, managing references, or turning notes into a submission-ready PDF.'
---

# LaTeX Academic

## Toolchain availability (verify first)

Before assuming a local compile loop, check what is actually installed:
`Get-Command pdflatex, xelatex, latexmk, biber, bibtex, pandoc, soffice -ErrorAction SilentlyContinue`
(or `latexmk -v`, `biber -v`, `pandoc -v`). If the TeX toolchain is missing, use one of two routes:

| Route | When | Cost |
|---|---|---|
| **Overleaf** | Anything that must be submitted soon | Zero install, real-time PDF |
| **Local MiKTeX** | Offline work, custom classes, large bibliographies | ~1 GB |

Local install, in this order:

```powershell
winget install --id MiKTeX.MiKTeX -e        # needs Strawberry Perl for biber
winget install --id StrawberryPerl.StrawberryPerl -e
winget install --id JohnMacFarlane.Pandoc -e
```

Verify: `latexmk -v`, `biber -v`, `pandoc -v`. MiKTeX prompts to install missing
packages on first compile — accept, or run `initexmf --mkmaps`.

Do not claim a PDF was generated on this machine until `latexmk` exists and exits 0.

## Minimal thesis skeleton

```
thesis/
  main.tex            % \documentclass, \begin{document}, \include per chapter
  chapters/           % 01-intro.tex, 02-methods.tex, ...
  figures/            % pdf/png only; EPS needs epstopdf
  refs.bib
  .latexmkrc          % optional: set engine and biber
```

`main.tex` order that avoids the classic pain:

```latex
\documentclass[12pt,letterpaper]{report}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}      % harmless on modern engines, required on old ones
\usepackage{lmodern}
\usepackage[spanish,english]{babel}   % last language wins as default
\usepackage{graphicx}
\usepackage{booktabs}            % tables: no vertical rules
\usepackage{siunitx}             % numbers and units
\usepackage{hyperref}            % load near the end, before cleveref
\usepackage{cleveref}
\addbibresource{refs.bib}        % biblatex; for plain BibTeX use \bibliography{refs}
\begin{document}
\include{chapters/01-intro}
\printbibliography
\end{document}
```

## Compile loops

```powershell
latexmk -pdf main.tex            # handles bibtex/biber + reruns automatically
latexmk -pvc -pdf main.tex       # watch mode while editing
latexmk -C                      # clean aux files
```

Without latexmk, the correct manual order is: engine → `biber main` (or
`bibtex main`) → engine → engine. Citations showing as `[?]` almost always mean
the bibliography step was skipped or the `.bib` key is misspelled.

## References

- `biblatex` + `biber` for anything new: better Unicode, better sorting, per-entry
  fields. `natbib` + `bibtex` only for journals that require it.
- Get the BibTeX from the publisher or DOI (`https://doi.org/<doi>` → "Cite as"),
  never retype it. Retried entries are the main source of broken references.
- Required fields by type: `@article` needs author, title, journal, year,
  volume; `@inproceedings` needs booktitle; `@book` needs publisher.
- Duplicates: `biber --tool --output-file=clean.bib refs.bib` normalizes.

## Tables and figures

- `booktabs` (`\toprule \midrule \bottomrule`), no vertical lines, captions above
  tables and below figures.
- Wide tables: `\begin{table*}` in two-column classes, or `tabularx` with
  `X` columns. Never `\resizebox` a table — the font sizes stop matching.
- Figures: vector (`.pdf`) for plots, `.png` ≥300 dpi for raster. Always
  `\includegraphics[width=\linewidth]`, never a fixed cm width.
- `\label` after `\caption`, and reference with `\cref{fig:x}` so the word
  ("Figure") comes from `cleveref`.

## Errors and what they actually mean

| Symptom | Cause | Fix |
|---|---|---|
| `! Undefined control sequence` | Package not loaded, or typo in macro name | Check `\usepackage` list; the line number points to the *use*, not the definition |
| `! Missing $ inserted` | `_`, `^`, `&`, `%`, `#` in text | Escape them (`\_`, `\&`, `\%`) or wrap math |
| `! LaTeX Error: File 'x.sty' not found` | Package missing | MiKTeX installs on the fly; on TeX Live use `tlmgr install x` |
| `! Package biblatex Error: File 'main.bbl' not created` | biber never ran or crashed | Run `biber main` and read its own log |
| `Citation 'key' undefined` | Key mismatch or stale `.aux` | Grep the key in the `.bib`; `latexmk -C` and rebuild |
| `! TeX capacity exceeded` | Infinite loop, usually a missing `\end{...}` or `\fi` | Bisect by commenting `\include` lines |
| Output PDF unchanged | Stale aux or wrong engine | Clean build; confirm with `latexmk -g` |

Read `main.log` bottom-up: the first `!` line is the real error, everything after
is cascade noise.

## Markdown ↔ LaTeX

```powershell
pandoc notes.md -o paper.pdf --pdf-engine=xelatex -V geometry:margin=2.5cm
pandoc paper.tex -o paper.docx          # supervisor wants Word
pandoc thesis.tex -t markdown -o thesis.md   # extract for review or LLM input
```

Pandoc drops custom macros; for anything with a university class, write LaTeX
directly and use pandoc only for the literature notes.

## Conventions

- One sentence per line in the source. Diffs stay readable and review is line-level.
- Never hardcode chapter numbers, figure numbers or page references.
- Keep `refs.bib` alphabetized and deduplicated before submission.
- Spanish text with `babel[spanish]`: `\decimalpoint`, and `siunitx` handles units.
- A thesis compiles from a clean checkout: test with `latexmk -C; latexmk -pdf`.

