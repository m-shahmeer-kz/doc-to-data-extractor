# Buyer test - v1.0.0 (frozen 356dbaf8...)

Scored against expected.json / CRITERIA.md (written before the run).

- **Values:** 9/9 rows present, 0 wrong values (net, VAT, total, amount due, dates, numbers, VAT IDs checked).
- Avv. Bianchi: amount due 2,404.80 after 450.00 withholding - correct.
- CloudHost: 2025-03-04 (US order) - correct.
- Mayer: 14 lines, carry-forward row not counted, two VAT rates, **bad VAT ID check digit flagged** - correct.
- Receipt 7.40 / 0.67 - correct; scan - correct.
- E-invoices: 31 and 32 (.p7m) pass; **33 rejected 00422**, **34 rejected 00445** - correct.
- The buyer also spotted three flaws in *our test data* that we had not planted (the lawyer's invoice prints the
  café's own IBAN; invoice 32 has another customer's address; "art. 7-ter" cited for an Italian customer).

**Workarounds needed: 5** (the criteria count these):
1. CSV amounts with uneven decimals (`64.0`) - fixed by the buyer with its own script.
2. Export dropped `document_issues`, so a doubtful invoice showed plain `OK`.
3. No decimal-comma option for Italian Excel.
4. Receipts exported with an empty net column.
5. Tool OCR missed the totals of a tilted receipt photo; no way to record "checked by eye".
Plus documentation gaps: where to save JSONs, `.check.json` picked up by a later glob, withholding sign,
meaning of net_total with other charges, how to export e-invoices together, 00445 not mentioning the summary.

All fixed in v1.0.1 (see git log). While fixing, a new test found that short codes could match inside unrelated
text ("PO-1" matched); grounding of IDs now requires a whole-token match.

## Rerun on v1.0.1 (fresh agent)

- 9/9 rows, **0 wrong values**, CSV made by the skill's own export with no post-processing (decimal comma, `;`).
- Statuses: Mayer REVIEW (VAT ID), 4 purchases "OK - SEE NOTES", e-invoices 31/32 PASS, 33 (00422) and 34
  (00445, on line and summary) WOULD BE REJECTED.
- Remaining small gaps reported: no hint that tesseract was installed, no amount due on receipts, own notes on
  e-invoice rows, no warning for invoices dated long before sending, `--delimiter` not mentioned. All handled in
  v1.0.2. Not handled (out of scope, stated): currency conversion and cross-document checks.
