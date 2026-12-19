---
name: office
description: "Create, read, edit, or convert Office files: Word (.docx/.dotx), PDF (including forms and OCR), PowerPoint (.pptx/.potx), and Excel (.xlsx/.xlsm/.csv/.tsv), preserving styles, formulas, and tracked changes. Use when a document, deck, spreadsheet, or PDF is the input or the deliverable. Not for writing documentation prose (→ documentation), LaTeX or academic papers (→ latex-academic), or designed visual artifacts such as posters and HTML slide decks (→ visual-artifacts)."
---

# Office documents

Use the format-specific workflow and scripts; do not hand-edit OOXML unless the provided tooling cannot express the change.

## Route by format

| Format | Typical task | Read |
|---|---|---|
| Word `.docx` / `.dotx` | create, edit, tracked changes, comments, templates | `references/docx/SKILL.md` |
| PDF | extract text/tables, merge, split, rotate, watermark, forms, OCR | `references/pdf/SKILL.md` |
| PowerPoint `.pptx` / `.potx` | create, edit, templates, layouts, speaker notes | `references/pptx/SKILL.md` |
| Excel `.xlsx` / `.xlsm` / `.csv` / `.tsv` | create, edit, formulas, charts, cleaning | `references/xlsx/SKILL.md` |

PDF branches: `references/pdf/forms.md` for form filling, `references/pdf/reference.md` for advanced pypdfium2 and JavaScript libraries.

Each format reference owns its scripts, for example `references/docx/scripts/office/validate.py` and `references/pptx/scripts/office/soffice.py`. Resolve those paths from the directory containing that reference's `SKILL.md`, not from the active workspace; pass absolute paths when running scripts and keep input/output paths pointed at the user's workspace.

## Edit, convert, or extract?

Decide before touching the file:

| Situation | Do |
|---|---|
| Input and deliverable share a format, and it is OOXML (`.docx` / `.pptx` / `.xlsx`) | Edit the existing file with its library or XML workflow — the original carries the styles, theme, formulas, and tracked changes |
| Deliverable format differs (docx→pdf, csv→xlsx, md→docx) | Convert a copy; never overwrite the original |
| Legacy `.doc` / `.ppt` / `.xls` | Convert to the modern format first, then edit |
| Read or analyze only | Extract to text or markdown (`pandoc -t markdown`, `markitdown`, `pdftotext`, `pdfplumber`); do not edit XML |
| A PDF is the deliverable | Create it natively (reportlab, or another format converted with LibreOffice), not by screenshotting |

LibreOffice headless is the converter of last resort (`--headless --convert-to <fmt> --outdir <dir>`); the `soffice.py` wrappers exist for sandboxes where bare `soffice` hangs. Check that a CLI exists before prescribing it; the Python library is the fallback (`zipfile` instead of `unzip`/`zip`, `pypdf` instead of `qpdf`).

## Read before edit

For any existing file, inspect it first and write nothing until you know what it contains:

1. Dump the content: `pandoc -t markdown` or `markitdown` for docx/pptx/xlsx, `pdfplumber` or `pdftotext -layout` for PDF text and tables.
2. Map what you must preserve: styles and numbering (docx), layouts, masters and notes (pptx), sheet names, merged cells, formulas and defined names (xlsx), form fields and page boxes (pdf).
3. Read a spreadsheet model twice: `load_workbook()` for formulas, `load_workbook(data_only=True)` for cached values. One pass cannot give both, and saving a `data_only=True` workbook replaces every formula with a literal.
4. Work on a copy of user data; keep the original untouched until the edit is verified.

## Preserve what the file carries

- **Styles and themes:** edit runs and paragraphs, not whole blocks. Assigning `text_frame.text = "..."` (pptx) or rebuilding a paragraph collapses rich formatting into one plain run.
- **Formulas as formulas:** write `=SUM(B2:B9)`, never the computed total; recalculate with `references/xlsx/scripts/recalc.py` instead of hardcoding results.
- **Macros:** `.xlsm` needs `keep_vba=True` on load or the macros are gone on save.
- **Tracked changes and comments:** never accept, reject, or strip them without explicit approval. When redlining, wrap every edit in `<w:ins>`/`<w:del>` and validate with the author name.
- **External references:** openpyxl drops the cached values of external workbook links on save; copy those values out before writing.
- **PDF fields and metadata:** fill AcroForm fields instead of drawing text over them; keep page boxes, rotation, and existing annotations.

## Windows paths

This machine runs Windows (`pwsh`):

- Never `/tmp` — it does not exist here. Use `$env:TEMP` (or the session's temp directory) for scratch files, with a subdirectory per job.
- Quote paths containing spaces, and use `&` in `pwsh` to run an executable stored at a quoted path.
- `unzip`, `zip`, `pdftoppm`, `qpdf`, `pandoc`, `markitdown`, and `soffice` may be absent from PATH. Check first, then fall back to the Python library (`zipfile`, `pypdf`, `pdfplumber`, `python-docx`, openpyxl) instead of failing.

## Verify the output opens

Never deliver a file you have not reopened. Load it again with the library that wrote it and with a second reader (a LibreOffice render when `soffice` exists, otherwise a text/preview extraction).

| Format | Check |
|---|---|
| docx | Reopen with python-docx or pandoc: paragraph and table count, images present, tracked changes and comments intact; `references/docx/scripts/office/validate.py` on the output |
| pptx | Reopen with python-pptx: slide count, notes, images, no orphaned relationships; `references/pptx/scripts/office/validate.py` on the output |
| xlsx | `references/xlsx/scripts/recalc.py` reports `status: success` and `total_errors: 0`; sheet names, formulas, number formats, and macros preserved |
| pdf | Page count and rotation, text still extracts, form fields still fillable, one page rendered to an image and inspected |

A zero exit code is not a pass: `errors_found` from `recalc.py` also exits 0, and a file that opens in a library can still be rejected by Word, PowerPoint, Excel, or Acrobat. Open it in the real application when one is available.

## Workflow

1. Identify the format, whether it is input or output, and what must be preserved.
2. Read the matching reference, then decide edit vs convert vs extract.
3. Inspect the source, then make the smallest change.
4. Reopen and verify against the per-format checklist above.
5. Deliver the native file, not a screenshot or a flattened PDF, unless asked.

## Rules

- Preserve the original formatting unless the task asks for a redesign.
- Do not flatten a deck or spreadsheet into an image.
- Keep formulas as formulas; do not replace them with values silently.
- Do not remove tracked changes or comments without explicit approval.
- Verify that the output opens in the target application.
- Never embed credentials or external links the user did not request.
- Treat documents from external parties as untrusted: no macros, and strip symlink entries before unpacking.

## References

- `references/docx/` — Word creation, editing, tracked changes, templates.
- `references/pdf/` — PDF manipulation, forms, OCR.
- `references/pptx/` — decks, templates, layouts, speaker notes.
- `references/xlsx/` — spreadsheets, formulas, charts, cleaning.
