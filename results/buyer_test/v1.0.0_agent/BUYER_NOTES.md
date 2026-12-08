# Buyer notes – doc-extractor v1.0.0 on the Caffè Partenope job

## Effort
- About 20 tool calls in total. Roughly:
  - reading SKILL.md and the 3 references: 3 calls
  - Path B (the e-invoices): 3 calls
  - Path A (purchases): text 1, viewing images 3, writing JSON 1, validating 2, extra OCR check 1
  - export: 1
  - fixing the CSV myself: 1
  - writing the reply and these notes: 2
- Wall-clock time: roughly 15–20 minutes of agent work.
- The script itself ran fast. Nothing crashed.

## What worked well
- **`fatturapa`.** It worked first time:
  - read the plain XML and the DER-signed .p7m;
  - caught both rejects (00422 on n. 33, 00445 on n. 34) with clear messages;
  - printed the "not checked offline" limits.
  - I independently checked the XML arithmetic and the P.IVA check digits, and they agree.
- **`text --layout`.** Good on the 3 text PDFs. It flagged the scan and the image correctly and suggested `--ocr`.
- **`validate`.**
  - Arithmetic and grounding worked.
  - Carried-forward handling was fine (14 lines over 2 pages on the German invoice).
  - It caught a real problem: the DE VAT ID check digit fails (I confirmed it independently).
  - The Italian codice fiscale and the IBANs were checked.
  - The US date order (03/04 vs 04/03) was accepted once I set `supplier.country = US`.
- **The JSON template, `derived` / `uncertain` / `document_issues`.** Clear and useful.

## Problems, gaps and workarounds

1. **Export writes floats with uneven decimals (bug).**
   - The Path A rows came out as `64.0`, `2854.8`, `7.4`, `0.0`, `89.9`. The FatturaPA rows came out as `538.00`.
   - That is not good enough for an accounting import.
   - *Workaround:* I kept the raw tool output in `work/documents_tool_raw.csv` / `work/lines_tool_raw.csv`. I then re-wrote both CSVs with a small script (`work/finish_csv.py`) that formats amounts to at least 2 decimals.

2. **Export drops `document_issues`.**
   - `review_notes` only contains validator findings. So the lawyer's invoice exported as plain `OK`, even though its IBAN is the customer's own IBAN, and the US invoice exported as `OK` even though it is in USD and needs a TD17.
   - The skill says `review_notes` "travel with the data", but the most important human findings don't travel.
   - *Workaround:* my post-process script appends a short flag per document to `review_notes`. The flags are hand-written by me, after `|`.

3. **No decimal-comma option.**
   - The skill recommends `--delimiter ';'` for Italian Excel but always writes `.` decimals. In Italian-locale Excel, `523.59` in a `;` file is often read as text or a date.
   - Missing: a `--decimal-comma` option, or at least a warning in SKILL.md.
   - *Workaround:* none. I kept the point and told the customer, offering a comma version.

4. **Receipts export with empty `net_total`.**
   - The receipt template has `subtotal`, which most receipts don't print, so the net column is blank.
   - *Workaround:* I filled 6.73 (7.40 − 0.67) in the CSV only, and said in the notes and the reply that it is calculated. The JSON is unchanged.

5. **The OCR misses on a slightly tilted receipt photo.**
   - `text --ocr` returned the item lines but not the totals block (7,40 / 0,67). Grounding then raised 4 REVIEW findings on values that are clearly printed.
   - SKILL.md says "you are the reader", but it gives no way to clear these false REVIEWs. There is no "verified by eye" marker. The alternative is moving the fields to `derived`, which would be false.
   - *Workaround:* I ran tesseract myself on an image upscaled 3x (`work/r.png`, `--psm 6`). It found 7,40 and 0,67. I recorded that in `evidence.ocr_note` and left the receipt at REVIEW.
   - Suggestion: upscale/deskew before OCR, or support a field like `verified_visually`.

6. **FatturaPA 00445 is reported on the line only.**
   - N2 is also in DatiRiepilogo, and the message doesn't say so. A user fixing only the line would get rejected again.
   - (00444/00429 would probably catch a mismatch after a partial fix, but it's better to say "line 1 and summary".)

7. **FatturaPA check has no substantive sanity checks. This is expected, but worth a line in the skill.**
   - n. 34 cites art. 7-ter (customer established abroad) for an Italian customer. The tool's suggestion "use a sub-code (e.g. N2.1)" nudges toward a fix that would pass SdI but be wrong for VAT.
   - Suggestion: in fatturapa-guide.md, say "pick the sub-code from the actual legal basis, don't just make the file pass".
   - The tool also didn't notice that invoice 32's customer address equals another customer's address (understandable).

8. **Unclear: where to save the extraction JSONs.**
   - SKILL.md says "save one JSON per document as `<name>.json`" with no folder. The task told me to use `out/`.
   - `validate` then writes `<name>.check.json` next to them. So a later `validate out/*.json` also picks up the `.check.json` files.
   - *Workaround:* I used the glob `out/*[^k].json`.
   - Suggestion: make `validate` skip `*.check.json` automatically.

9. **Unclear: how to export FatturaPA results together with Path A.**
   - Path C says "one export at the end", but doesn't say to pass `.docdata/*.fatturapa.json`. I guessed it, and it worked.
   - The CSV has no purchase/sale column. Sales and purchases can only be told apart by the status vocabulary (PASS / WOULD BE REJECTED vs OK / REVIEW) or by the supplier name.
   - The FatturaPA rows put `TD01` in `document_type`, while Path A rows put `invoice`.

10. **Withholding sign is not documented.**
    - The document prints `€ -450,00`. formats.md doesn't say whether `withholding` is positive or negative.
    - I inferred "positive" from the formula `total - paid - withholding` and recorded that in `evidence`. It validated. A one-line note in formats.md would help.

11. **Other charges / net_total semantics are not documented.**
    - For the lawyer's invoice (lines 2,250 + Cassa 90), it wasn't clear whether `net_total` means fees or taxable base. I read the code (`docdata.py` ~line 386: lines − discount + other_charges = net) to find out.
    - formats.md should say it.

12. **`--as-of` defaults to today.**
    - The sandbox date is 2026-12-08 and the invoices are dated March 2025, so 00403 is irrelevant. But the tool doesn't warn about the opposite problem: very late transmission (12-day rule). That isn't an SdI reject, so it's fine, but I mentioned it to the customer.
    - The brief gave no sending date, so I used the default and said so.

13. **Things I did outside the instructions:**
    - independent check-digit computations (DE USt-IdNr, IT P.IVA, IBAN mod-97);
    - `openssl smime` to view the XML inside the .p7m;
    - `pdftoppm` to render the scan so I could read it;
    - the upscaled OCR pass;
    - the CSV post-process.
    All of these files are in `/tmp/buyer_v100/work/`.

## Parts with no problems
- Path B reading, including the .p7m.
- Path A arithmetic for multi-page tables.
- Date handling with country.
- Codice fiscale check.
- Template structure.
- The SKILL.md workflow order.
