---
name: latex-academic
description: 'Academic LaTeX: thesis and paper structure, biblatex/BibTeX references, tables and figures, latexmk compile loops, error triage, markdown conversion and the zero-install Overleaf route. Use when writing or debugging a .tex document, managing a .bib bibliography, or turning notes into a submission-ready PDF. Not for general prose documentation (documentation), Office file deliverables (office) or designed visual artifacts such as posters and slide decks (visual-artifacts).'
---

# LaTeX Academic

## Toolchain availability (verify first)

Check what is actually installed before promising a compile:
`Get-Command pdflatex, xelatex, lualatex, latexmk, biber, bibtex, pandoc, tectonic -ErrorAction SilentlyContinue`
(or `latexmk -v`, `biber -v`, `pandoc -v`).

| Route | When | Notes |
|---|---|---|
| **Overleaf** | Anything that must be submitted soon | Zero install, real-time PDF, templates gallery |
| **TeX Live / MiKTeX** | Offline work, custom classes, large bibliographies | Full package set |
| **Tectonic** | CI, reproducible builds, one binary | XeTeX-based, fetches packages on demand |

TeX Live 2026 (released March 2026) is the current release; `tlmgr update --self --all` keeps an install current. On Windows:

```powershell
winget install --id MiKTeX.MiKTeX -e                 # needs Strawberry Perl for biber
winget install --id StrawberryPerl.StrawberryPerl -e
winget install --id JohnMacFarlane.Pandoc -e
```

MiKTeX prompts to install missing packages on the fly; on TeX Live use `tlmgr install <pkg>`. Tectonic has no winget package: install it from its GitHub releases page or `cargo install tectonic`; `tectonic -X compile main.tex` downloads what it needs from its bundle on first run. It is ideal for CI, but its bundle snapshot can lag behind TeX Live, so a class that works on Overleaf may need a newer bundle.

Overleaf (2026): the Free plan has a short compile timeout and one collaborator per project; paid plans add history, track changes and Overleaf AI, which is now part of every plan with a daily allowance (Error Assist included). Limits change often: check overleaf.com before relying on them.

Do not claim a PDF was generated until `latexmk` exists and exits 0.

## Document skeleton

One entry file, everything else included. This layout survives a 200-page thesis:

```text
thesis/
  main.tex              % preamble + \begin{document} + includes
  preamble/packages.tex % optional: split the preamble once it grows
  preamble/macros.tex   % your own \newcommand definitions
  frontmatter/          % title page, abstract, acknowledgements
  chapters/             % 01-intro.tex, 02-methods.tex, ...
  figures/              % pdf/png; EPS needs epstopdf
  refs.bib
  .latexmkrc            % optional: pin engine and bibliography tool
```

Preamble order that avoids most clashes: class → encoding/fonts → language → geometry → typography → math → tables/figures → references → `hyperref` → `cleveref` (always last).

```latex
\documentclass[12pt,letterpaper]{report}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}           % required on old engines, harmless on modern ones
\usepackage{lmodern}
\usepackage[spanish,english]{babel}   % last language listed is the default
\usepackage{microtype}
\usepackage{csquotes}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{siunitx}
\usepackage{subcaption}
\usepackage[backend=biber,style=authoryear]{biblatex}
\usepackage{hyperref}                 % load near the end
\usepackage{cleveref}                 % after hyperref
\addbibresource{refs.bib}

\begin{document}
\pagenumbering{roman}                 % frontmatter: title, abstract, TOC in roman
\include{frontmatter/title}
\include{frontmatter/abstract}
\tableofcontents
\clearpage
\pagenumbering{arabic}                % chapters: arabic numbering restarts
\include{chapters/01-intro}
\include{chapters/02-methods}
\printbibliography
\end{document}
```

- `\include` forces page breaks and writes one aux file per chapter; `\input` does neither. Use `\include` for chapters, `\input` for preamble fragments.
- `\includeonly{chapters/02-methods}` in the preamble rebuilds a single chapter while drafting; the other aux files keep its citations and cross-references valid.
- Custom fonts or non-Latin scripts: switch to xelatex/lualatex with `fontspec` and drop `inputenc`/`fontenc`.

## Compile loop

```powershell
latexmk -pdf main.tex        # detects biblatex and runs biber; reruns until stable
latexmk -g -pdf main.tex     # force a rebuild when latexmk thinks it is up to date
latexmk -pvc -pdf main.tex   # watch mode while editing
latexmk -C                  # clean aux files (keep the PDF with -c)
latexmk -pdf -halt-on-error -interaction=nonstopmode main.tex   # CI: fail fast, never wait for input
```

- `latexmk` is the loop: it reads the dependency files, knows to run biber for biblatex, and repeats engine passes until cross-references settle. Do not hand-run four passes unless latexmk is unavailable.
- Manual order: engine → `biber main` (or `bibtex main`) → engine → engine. `biber` takes the job name with no extension; it reads the `.bcf` control file and writes the `.bbl`.
- Wrong bibliography tool is the classic failure: a biblatex document built with `bibtex` ends with an empty bibliography. The log says `Please (re)run Biber`.
- Pin the engine in `.latexmkrc` instead of retyping flags: `$pdf_mode = 1;` (pdflatex), `4` (lualatex), `5` (xelatex).

## References workflow

- Default for anything new: `biblatex` + `biber`. Unicode-aware, `sortlocale` for Spanish sorting, per-entry fields, and the style lives in the preamble instead of a `.bst` file. Keep `natbib` + `bibtex` only when a journal template requires it.
- Manage the database in Zotero with Better BibTeX, exported with "Keep updated": the `.bib` file refreshes itself and citation keys stay stable. Export BibLaTeX format when the document uses biblatex.
- Never retype an entry: take it from the publisher page or the DOI ("Cite as"). Retyped entries are the main source of broken references.
- Required fields by type: `@article` author, title, journal, year, volume; `@inproceedings` booktitle; `@book` publisher.
- Normalize and dedupe before submission: `biber --tool --output-file=clean.bib refs.bib`.
- `\nocite{*}` prints the whole database (reading lists); a `refsection` per chapter plus `\printbibliography` inside it gives per-chapter lists.

## Tables and figures

- Tables with `booktabs`: `\toprule`, `\midrule`, `\bottomrule`, no vertical rules, no double rules. `\centering` inside the float, not `\begin{center}` (it adds vertical space).
- Numbers with `siunitx` v3: `S` columns align on the decimal point, the unit goes in the header, not in every cell (`\unit{\metre\per\second}`); in text `\qty{9.81}{m/s^2}` (`\SI` is deprecated).
- Subfigures with `subcaption` (`\begin{subfigure}`), never the deprecated `subfig`/`subfigure`.
- Captions above tables and below figures; `\label` immediately after `\caption`; reference with `\cref{fig:x}` so the word ("Figure") comes from cleveref.
- Figures: vector PDF for plots, PNG ≥300 dpi for raster. Always `\includegraphics[width=\linewidth]`, never a hardcoded cm width.
- Wide tables in a two-column class: `table*` with `tabularx` `X` columns. Never `\resizebox` a table: the font sizes stop matching.

## Journal and thesis templates

- Start from the official sample of the class, compile it unchanged, then move your content in. Do not "fix" the template layout.
- IEEE: `IEEEtran` (`\documentclass[conference]{IEEEtran}` or `journal`), starting from the official sample shipped with the class; use `IEEEtran` bibliography style or `biblatex-ieee`. The class sets its own geometry, so do not load `geometry`.
- ACM: `acmart`, option `sigconf` for two-column proceedings, `manuscript` for single-column submission, `acmsmall` for journals; use the official `sample-*.tex`. It already loads `hyperref`, `natbib` and many packages, so duplicating them causes clashes.
- Elsevier: `elsarticle` with `\begin{frontmatter}` and `elsarticle-num`/`elsarticle-harv`; many Elsevier journals now ship `cas` classes (`cas-dc`, `cas-sc`) instead.
- Thesis: use the university class when one exists and read its manual; otherwise `memoir` or KOMA-Script `scrbook` age better than `report`.

## Errors and what they actually mean

| Exact message | Cause | Fix |
|---|---|---|
| `! Undefined control sequence.` | Package not loaded, or macro typo | Check the `\usepackage` list; the line number points to the *use*, not the definition |
| `! Missing $ inserted.` | `_ ^ & % #` in text mode, or math not wrapped | Escape (`\_ \& \% \#`) or wrap in `$...$` |
| `! Misplaced alignment tab character &.` | Raw `&` in text, or `&` outside a tabular | Use `\&`, or put it inside the tabular |
| `! Extra alignment tab has been changed to \cr.` | More `&` cells than the column spec declares | Count columns in the tabular header |
| `! LaTeX Error: File 'foo.sty' not found.` | Package missing | MiKTeX installs on the fly; TeX Live: `tlmgr install foo`; Overleaf: upload or check its package list |
| `! LaTeX Error: Environment foo undefined.` | Environment package missing | Load the package that defines it |
| `Package biblatex Error: File 'main.bbl' not created` / `Please (re)run Biber on the file:` | biber never ran or crashed, or the backend is bibtex | Run `biber main`, read its own log; check `backend=biber` |
| `LaTeX Warning: Citation 'key' on page 1 undefined` | Key mismatch or stale aux | Grep the key in the `.bib`; `latexmk -C` and rebuild |
| `! TeX capacity exceeded, sorry [input stack size=...]` | Infinite recursion: missing `\end{...}` or `\fi`, or a macro calling itself | Bisect by commenting `\include` lines |
| `! Package inputenc Error: Unicode character X (U+XXXX) not set up for use with LaTeX.` | Character unknown to the encoding | Compile with xelatex/lualatex, or declare the character |
| `LaTeX Font Warning: Font shape 'OT1/cmr/m/n' ... not available` | Wrong/missing font encoding | Add `\usepackage[T1]{fontenc}` and `lmodern` (or `fontspec` on xelatex/lualatex) |
| `! LaTeX Error: Command \foo already defined.` | Package clash or double load | Load order; `\providecommand` instead of `\newcommand` |
| `! Dimension too large.` | Absurd coordinate or image size, usually TikZ | Check the units; scale the picture instead |
| Output PDF unchanged | Stale aux or wrong engine | `latexmk -g`, or clean with `latexmk -C` |

Read the log bottom-up: the first `!` line is the real error, everything after is cascade noise. For a `!` with no obvious source, search the exact message on TeX Stack Exchange rather than guessing.

## Markdown ↔ LaTeX

```powershell
pandoc notes.md -o paper.pdf --pdf-engine=xelatex -V geometry:margin=2.5cm
pandoc notes.md -s -o notes.tex                 # bootstrap a .tex skeleton
pandoc draft.md --citeproc --bibliography=refs.bib -o draft.pdf --pdf-engine=xelatex
pandoc paper.tex -o paper.docx                  # supervisor wants Word
pandoc thesis.tex -t markdown -o thesis.md      # extract for review or LLM input
```

Pandoc drops custom macros; for anything with a university class, write LaTeX directly and use pandoc only for literature notes and drafts.

## Conventions

- One sentence per line in the source: readable diffs, line-level review.
- Never hardcode chapter, figure or page numbers.
- Keep the `.bib` alphabetized and deduplicated before submission.
- Spanish text with `babel[spanish]`: `\decimalpoint`, and `siunitx` handles units.
- A thesis must compile from a clean checkout: test `latexmk -C; latexmk -pdf`.
