# Buyer notes – doc-extractor v1.0.1 on the Caffè Partenope job

## Steps taken

- **8 script runs:**
  - `fatturapa` ×1
  - `text --layout` ×1
  - `text --layout --ocr` ×1
  - `template` ×1
  - `validate` ×2 (all five files, then Mayer again)
  - `export` ×1
  - `--help` ×1
- **About 18 tool calls in total**, including reading SKILL.md and the three reference files, viewing the scan and the photo, an independent check-digit recomputation, and writing the 5 JSONs.
- **One fix round.** Only Mayer needed one: the VAT ID failed its check digit, the document really prints it that way, so I kept it and added a `document_issues` line. It stays REVIEW, which is correct per the skill.

## What worked well (no problems)

- **Path choice.** The "mix" row of the table was clear: B for the XML, A for the rest, then one export.
- **`fatturapa`:**
  - Read the signed `.p7m` (DER) without trouble.
  - Found the two real rejects: 00422 on n.33 (lines 180 vs summary 200) and 00445 on n.34 (generic N2, in the line and in the summary).
  - Printed the "not checked offline" limits as promised.
  - Results matched my own reading of the XML.
- **`text`:**
  - `--layout` handled the 2-page German table well.
  - Showing three OCR passes was useful: one pass got "3,50" right where two read "3,59".
- **`validate`:**
  - The arithmetic is thorough: 53 checks, multi-rate, withholding plus cassa.
  - The German USt-IdNr check digit correctly caught DE 812 345 674. I confirmed it independently: the check digit should be 3.
  - Grounding passed on all 5 files.
- **`export`:**
  - `--decimal-comma` gave exactly the `;` + `1234,56` file the customer asked for, with BOM.
  - `review_notes` carried my `document_issues`, `derived` and `verified_visually`.
  - The status values (`OK - SEE NOTES`, `WOULD BE REJECTED`) are clear.
- **Bugs or crashes:** none.

## Unclear or missing in the instructions, and the workarounds I used

1. **`text` did not say whether tesseract was installed.** It printed "rerun with --ocr if tesseract is installed", so I had to run `which tesseract` myself, then run `text` a second time. The script could detect tesseract and either OCR automatically or say "tesseract found: add --ocr".
2. **Viewing a scanned PDF page is not covered.** SKILL.md says "look at the page image yourself" but gives no command to make one. I rendered it with `pdftoppm` (outside the skill) into `.docdata/img/`. A `docdata.py render` command, or a line in the guide, would help.
3. **Receipts have no `paid` / `amount_due`, so the CSV `amount_due` is empty for the receipt.** The customer explicitly asked for "how much is actually due" on every row.
   - The receipt template has no such fields and the docs don't say what to put.
   - I left the cell empty and explained it in REPLY. I did not post-process the CSV.
4. **No currency normalisation in the export.**
   - The USD invoice sits in the same `net/vat/total` columns as the EUR ones, with only the `currency` column to tell them apart.
   - That is honest, but risky for an accounting import.
   - There is no guidance on a EUR column or exchange rates. I reported it to the customer and did not convert.
5. **VAT IDs are not normalised in the export.**
   - The "copy exactly" rule gives `DE 812 345 674` (spaces), `08123450630` (no prefix) and `IT04765430634` (FatturaPA) in one column.
   - The checker already ignores spaces and dots. An optional normalised column (e.g. `supplier_vat_id_norm`) would make the CSV import-ready.
   - Not post-processed; reported to the customer.
6. **FatturaPA rows cannot carry the agent's own review notes.** The CSV row for n.32 says just `PASS`, and n.34's notes only mention 00445. My findings exist only in REPLY.md:
   - n.32: the customer address is Hotel Medina's.
   - n.34: "Art. 7-ter" / N2.1 is impossible for an Italian customer (the guide itself says to raise this).
   A way to attach notes to a `.fatturapa.json`, such as an `agent_notes` field that export copies, is missing.
7. **The obvious "fix" for 00445 is wrong.** The checker message ("replace it with the sub-code that matches the legal basis (N2.x)") nudges toward N2.1. The fatturapa-guide correctly warns that "7-ter + Italian customer" is a contradiction, but only the guide says so; the command output doesn't. I followed the guide and did not suggest N2.1.
8. **No warning about stale dates.** `--as-of` defaults to today (2026-12-08) and the invoices are from March 2025. The checker only tests for future dates (00403), so nothing warns that sending 20 months late breaks the 12-day issuing term. I raised it with the customer myself, as a question, since the brief says they are "about to send".
9. **No cross-document checks.**
   - The most important finding was that the lawyer's invoice prints the café's own IBAN. The skill has no check comparing IBANs across documents or against the client's own accounts. I found it by reading.
   - Same for the wrong customer address on e-invoice 32, which I found by comparing it with the Vesuvio scan.
   - Not a bug, but worth a "compare across documents" tip in SKILL.md.
10. **Undocumented: derived fields seem to be skipped in grounding.** Mayer's `vat_total` 86,19 is not printed anywhere, yet grounding reported 90/90 found. formats.md doesn't say derived values are excluded. I'm inferring it.
11. **`verified_visually` is slightly misleading.** I listed `supplier.address` for the scan because OCR read "Umberto | 300" where the paper says "Umberto I 300". Grounding matched it anyway, fuzzily, but export still writes "read by eye only: supplier.address". Harmless, but the guidance ("only if the OCR missed it") is hard to apply when the fuzzy match succeeds.
12. **Judgment calls I made, all listed in `derived`:**
    - Vesuvio `paid = total` (from "contanti alla consegna"), so amount due is 0.
    - Receipt quantities and unit prices of 1 for single items.
    - Mayer `amount_due` = total.
    The skill doesn't say whether a printed total with no "amount due" line should fill `amount_due`.
13. **Minor:**
    - `--delimiter` exists in the CLI but isn't mentioned in SKILL.md.
    - The template `notes` field says "Delete this note"; I omitted it, with no effect.

## Deliverables

- `/tmp/buyer_v101/out/documents.csv`: 9 rows, `;` separator, decimal comma
- `/tmp/buyer_v101/out/lines.csv`: 31 rows
- `/tmp/buyer_v101/out/*.json` and `*.check.json`: 5 purchase documents
- `/tmp/buyer_v101/.docdata/*.fatturapa.json`: 4 e-invoices
- `/tmp/buyer_v101/out/REPLY.md`
