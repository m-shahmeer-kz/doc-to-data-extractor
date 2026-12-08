# Document-to-Data Extractor

**From messy invoices to data you can trust.** A paid AI-agent skill (Claude Code, Codex, Cursor, Gemini CLI) that turns PDF
invoices, scans, receipt photos and Italian **FatturaPA** e-invoices into clean JSON or CSV, then proves the result: every total is
re-added, every date is real, VAT numbers, codice fiscale and IBANs pass their check digits, and every value must appear in the
document. Anything it can't prove is flagged instead of guessed.

**[Get it on Agensi ($12)](https://www.agensi.io/skills/document-to-data-extractor-invoices-fatturapa-to-csv)** · **[Results page](https://m-shahmeer-kz.github.io/doc-to-data-extractor/)**

This repository is the public showcase: true results, the blind test, the buyer test, example output. The skill itself is sold on Agensi.

## What it checks

- **Arithmetic:** quantity x price, lines to net, VAT per rate, net + VAT = total, total - withholding = amount due
- **Dates:** real calendar dates, day/month order from the supplier's country, due date after issue date
- **IDs:** VAT numbers (check digits for 14 countries, format for the rest of the EU, CH, NO), Italian codice fiscale, IBAN (+ IT/FR/BE/ES national checks), BIC, currency
- **Grounding:** every extracted value must be found in the document text, so misreads and invented values are caught
- **FatturaPA:** reads .xml and signed .xml.p7m, runs the SdI rules that work offline (00400-00475, Natura codes, registry check digits) and names the code
- **Export:** one CSV row per document and per line, decimal comma for Italian Excel, status and review notes in every row

## True results

| Test | Result |
|---|---|
| Blind test, 16 sealed FatturaPA files (6 clean, 10 with one planted SdI error), frozen v1.0.0 | **10/10** caught and named, **0** false alarms (agent without the skill: 10/10, **1** false alarm) |
| Blind test, 12 real ZUGFeRD / Factur-X PDF invoices, embedded XML removed (XML = truth) | **96/96** fields correct, 0 silent errors (without the skill also 96/96); **8** fields sent to review vs **16** |
| Buyer test: a café's March folder (PDFs, scan, receipt photo, signed e-invoices) | v1.0.0: 9/9 documents right, but 5 agent workarounds; v1.0.1: 9/9 with the skill's own CSV (not blind) |
| Development files: 20 broken FatturaPA files | 19/19 broken ones caught (the 20th is identical to a valid file) |

Honest notes: on clean text PDFs a strong agent already reads these fields correctly, so the skill did not change PDF accuracy;
it halved the review load. The v1.0.0 checker alone only *warned* on a seller partita IVA with a wrong check digit (the agent
rejected the file itself); since v1.0.3 that is a reject (10/10, 0 false alarms, measured after the labels were opened, so not blind).
Details: [`results/blind/RESULTS.md`](results/blind/RESULTS.md).

## Folders

- `results/blind/` - protocol, selection notes (sources with commits and licenses), sealed labels, both arms' answers, scoring script (and its pre-run copy), score
- `results/buyer_test/` - brief, expectations written first, data generator, both agent runs with their notes
- `results/dev/` - development checks
- `results/freeze/` - hashes of every frozen version
- `examples/` - the buyer-test CSV and the FatturaPA check output
- `docs/` - the results page (built from `results/` by `docs/build.py`)

Made by [Muhammad Shahmeer](https://m-shahmeer-kz.github.io/) · Data Science MSc, University of Naples Federico II.
Public test files belong to their authors and are linked (with commit and hash), not copied. © 2026, all rights reserved.
