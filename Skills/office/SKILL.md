---
name: office
description: "Create, read, edit, or convert Office files: Word (.docx/.dotx), PDF, PowerPoint (.pptx/.potx), and Excel (.xlsx/.xlsm/.csv). Use when a document, deck, spreadsheet, or PDF is the input or the deliverable."
---

# Office documents

Use the format-specific workflow and scripts; do not hand-edit OOXML unless the provided tooling cannot express the change.

## Route by format

| Format | Read |
|---|---|
| Word `.docx` / `.dotx` | `references/docx/SKILL.md` |
| PDF: extract, merge, split, rotate, watermark, forms, OCR | `references/pdf/SKILL.md` |
| PowerPoint `.pptx` / `.potx` | `references/pptx/SKILL.md` |
| Excel `.xlsx` / `.xlsm` / `.csv` / `.tsv` | `references/xlsx/SKILL.md` |

## Workflow

1. Identify the format, whether it is input or output, and what must be preserved.
2. Read the matching reference. Resolve its relative script and resource paths from the directory containing that reference's `SKILL.md`, not from the active workspace; pass absolute paths when running scripts and keep input/output paths pointed at the user's workspace.
3. Make the smallest change; preserve styles, themes, formulas, and tracked changes.
4. Reopen the result and verify: page count, slide count, formulas, images, links, fonts.
5. Deliver the native file, not a screenshot or a flattened PDF, unless asked.

## Rules

- Preserve the original formatting unless the task asks for a redesign.
- Do not flatten a deck or spreadsheet into an image.
- Keep formulas as formulas; do not replace them with values silently.
- Do not remove tracked changes or comments without explicit approval.
- Verify that the output opens in the target application.
- Never embed credentials or external links the user did not request.

## References

- `references/docx/` — Word creation, editing, tracked changes, templates.
- `references/pdf/` — PDF manipulation, forms, OCR.
- `references/pptx/` — decks, templates, layouts, speaker notes.
- `references/xlsx/` — spreadsheets, formulas, charts, cleaning.
