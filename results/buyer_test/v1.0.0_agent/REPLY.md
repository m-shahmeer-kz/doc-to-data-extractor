# Caffè Partenope S.r.l. – March folder

Ciao! I went through all 9 documents in `inbox/`: 5 purchase documents (3 PDFs, 1 scan, 1 receipt photo) and the 4 e-invoices the café is about to send.

**Short version**
- **2 of the 4 e-invoices would be rejected by SdI** (n. 33 and n. 34). Don't send them as they are. Fixes are below.
- **None of the 5 purchase documents can go straight into the VAT return without a decision from you.** The most urgent: **the lawyer's invoice asks to be paid on the café's own IBAN.** Please check that before anyone pays it.
- I didn't invent any figures. The two I calculated are marked as calculated. Every other amount is copied from the documents and added up again.

## 1. The spreadsheet

- `out/documents.csv`: one row per document (9 rows). Separated by semicolons, UTF-8. Columns: file, status, type, number, issue date, due date, currency, supplier name and VAT number, customer name and VAT number, net, VAT, total, **amount due**, IBAN, review notes.
- `out/lines.csv`: one row per line item (31 rows), in case you need it.
- **Decimals use a point (`523.59`), not a comma.** Please check your import mapping. If your software expects `523,59`, tell me and I'll make a version with commas.
- The rows with status `PASS` / `WOULD BE REJECTED` are the café's sales (the e-invoices). The rows with `OK` / `REVIEW` are its purchases.
- "Amount due" is total minus anything already paid or withheld. For the lawyer it is **2,404.80** (2,854.80 minus the 450.00 ritenuta). For the bar receipt it is 0.00, because it was paid by card.
- The `review_notes` column says, for each row, what needs checking. Keep that column when you import.

| Document | Net | VAT | Total | Due | Status |
|---|---|---|---|---|---|
| Bürotechnik Mayer GmbH 2025-1187, 11/03/2025 | 523.59 | 86.19 (German VAT) | 609.78 | 609.78 | REVIEW |
| CloudHost, Inc. CH-88213, 04/03/2025 | **USD** 64.00 | 0.00 | USD 64.00 | USD 64.00 | OK (but see below) |
| Avv. Laura Bianchi 12/2025, 05/03/2025 | 2,340.00 | 514.80 | 2,854.80 | 2,404.80 | OK (but see below) |
| Tipografia Vesuvio n. 88, 18/03/2025 (scan) | 175.00 | 38.50 | 213.50 | 213.50? | REVIEW |
| Bar Caffè Toledo receipt 0042-0117, 12/03/2025 | 6.73 (calculated) | 0.67 | 7.40 | 0.00 | REVIEW |
| e-invoice 31/2025 to Hotel Medina | 538.00 | 105.40 | 643.40 | 643.40 | PASS |
| e-invoice 32/2025 to Tipografia Vesuvio (.p7m) | 350.00 | 35.00 | 385.00 | 385.00 | PASS |
| e-invoice 33/2025 to Hotel Medina | 200.00 | 44.00 | 244.00 | 244.00 | **WOULD BE REJECTED** |
| e-invoice 34/2025 to Hotel Medina | 290.00 | 8.80 | 298.80 | 298.80 | **WOULD BE REJECTED** |

## 2. The four e-invoices: what SdI would reject

**n. 33/2025 (IT04765430634_00033.xml): rejected, error 00422**
- At 22%, the summary (DatiRiepilogo) shows ImponibileImporto **200.00**, but the two lines add up to **180.00**:
  - coffee 8 × 18.50 = 148.00
  - sugar 2 × 16.00 = 32.00
- The VAT (44.00), the total (244.00) and the payment amount (244.00) all follow the wrong 200.00.
- The file doesn't tell me which number is right, so please ask the café:
  - **If there are only those two items:** change the base to 180.00, the VAT to 39.60, and both ImportoTotaleDocumento and ImportoPagamento to 219.60.
  - **If an item worth 20.00 is missing:** add that line and leave the totals as they are.
- Until this is fixed, the figures in the CSV row for n. 33 are not reliable.

**n. 34/2025 (IT04765430634_00034.xml): rejected, error 00445**
- The barista course (250.00, line 1) uses the generic Natura **N2**, which SdI no longer accepts.
- N2 appears in **two places**, the line (DettaglioLinee) and the summary (DatiRiepilogo). Both need to change.
- ⚠ **Don't just change it to N2.1 to get it accepted.** The summary cites "Art. 7-ter DPR 633/72", which makes a service non-taxable in Italy only when the customer is established abroad. Hotel Medina is in Naples with an Italian partita IVA, so I doubt N2.1 is correct. Please decide the VAT treatment:
  - **Taxable at 22%:** base 290.00, VAT 63.80, total 353.80.
  - **Exempt:** for example N4, art. 10 n. 20, only if the café qualifies as a recognised training body, which seems unlikely.
  - **Something else.**
- The rest of the file adds up: 250.00 + 40.00 + 8.80 = 298.80.

**n. 31/2025 and n. 32/2025: they pass every check that can be done offline.** That is not a guarantee SdI will accept them. One thing on n. 32:
- The customer is TIPOGRAFIA VESUVIO DI ESPOSITO GENNARO, but the address in the file is **VIA MEDINA 5, 80133**. That is Hotel Medina's address.
- On its own invoice to the café, the Tipografia's address is **Corso Umberto I 300, 80138 Napoli**.
- SdI won't reject the file for this, but the address looks copied from the wrong customer.
- n. 32 is signed (.p7m). I read the XML inside the signature, but I didn't check whether the signature itself is valid.

**Timing**
- The four invoices are dated 20–25 March 2025. The check ran with today's date (8 December 2026), so error 00403 (invoice dated in the future) doesn't apply.
- If they really are being sent only now, they are well past the 12-day deadline for immediate invoices. That has penalty consequences, not just an SdI problem.

**What could not be checked offline**
- whether each partita IVA / codice fiscale exists in the Anagrafe Tributaria (00301–00311). All three P.IVAs in the files have valid check digits;
- whether an invoice is a duplicate of one already sent (00404/00409);
- the digital signature and the file-name rules (00001–00102).

## 3. Doubts in the purchase documents (VAT return)

1. **Avv. Laura Bianchi, fattura 12/2025: payment IBAN**
   - The IBAN printed for payment, IT49 S030 6903 4961 0000 0012 345, is **the café's own IBAN**. It is the same one the café puts on its sales e-invoices.
   - Please confirm the lawyer's real IBAN by phone or PEC before paying. This is either a template mistake or a payment-diversion attempt.
   - Everything else checks out: fees 2,250.00 + Cassa 4% 90.00 = taxable base 2,340.00; VAT 22% = 514.80; withholding 20% on 2,250.00 = 450.00; net to pay = 2,404.80. The lawyer's P.IVA and codice fiscale pass their check digits.
   - The café has to pay the **ritenuta of 450.00 with F24 (code 1040) by 16/04/2025**.
   - The PDF is only a courtesy copy. Record it from the FatturaPA in the cassetto fiscale.

2. **Bürotechnik Mayer GmbH (Munich), Rechnung 2025-1187: German VAT charged**
   - The invoice charges **German VAT** (19% and 7%, 86.19 in total), even though it prints the café's Italian USt-IdNr. IT04765430634.
   - A sale of goods between two VAT-registered businesses in different EU countries should normally be invoiced without VAT and reverse-charged in Italy (integrazione, TD18).
   - **These 86.19 are not deductible in the Italian VAT return.** The best fix is to ask Mayer for a corrected invoice.
   - Also on this invoice:
     - **Mayer's VAT number "DE 812 345 674" fails the German check digit**: by my calculation the last digit should be 3. I read it straight from the PDF text, so it isn't a misreading. Please check it on VIES.
     - The IBAN DE89 3704 0044 0532 0130 00 is valid, but it is the well-known **sample IBAN** used in banking documentation. Confirm the bank details before paying.
     - No due date is printed, only "payable within 14 days". I left the due date blank.
   - Arithmetic is fine: 14 lines over 2 pages, carried forward 432.92, net 523.59 (412.79 at 19% + 110.80 at 7%), total 609.78.

3. **CloudHost, Inc. (USA), CH-88213: USD and reverse charge**
   - **The amounts are in US dollars.** The CSV keeps USD 64.00, because the document has no exchange rate and I won't make one up. Use the rate of the invoice date.
   - The dates are US-style. 03/04/2025 = **4 March 2025**, due 04/03/2025 = 3 April 2025. Read the other way round, the due date would come before the invoice date.
   - The supplier is outside the EU, so the café must self-assess Italian VAT: autofattura **TD17**, 22% on the EUR amount. The invoice's note says "EU B2B service", which is inaccurate for a US company. The café's VAT number isn't on the invoice.

4. **Tipografia Vesuvio, fattura n. 88 of 18/03/2025: paper scan**
   - The numbers are fine: 500 business cards × 0.09 = 45.00; 2 roll-ups × 65.00 = 130.00; taxable base 175.00; VAT 22% 38.50; total 213.50. The P.IVA is valid.
   - It's a paper invoice between two Italian businesses. **The valid one is the FatturaPA in the cassetto fiscale.** Check it is there with the same amounts before deducting the 38.50.
   - It says "contanti alla consegna" (cash on delivery), and the folder has no proof of payment. So I **can't tell whether the 213.50 is still due**. The CSV shows it as due and the field is marked uncertain.
   - The café also invoiced this same business in March (n. 32, catering, 385.00). See the address problem above.

5. **Bar Caffè Toledo receipt, 12/03/2025: not an invoice**
   - It's a documento commerciale (scontrino) for 2 coffees, a cornetto and a juice, 7.40 including VAT. The 0.67 VAT is **not deductible**.
   - Whether it's a business cost at all is the client's call: it's breakfast at another bar.
   - The net 6.73 in the CSV is my calculation (7.40 − 0.67). Every other figure is printed on the receipt. I read them from the photo and checked them by adding up.

## What was checked
- **Purchases:** every amount re-added (line by line, per VAT rate, totals, amount due) and found in the document. The check tool's own OCR missed the totals on the tilted receipt photo, so I confirmed those by eye and with a second OCR pass.
- **All documents:** dates checked as real calendar dates, and every VAT number, codice fiscale and IBAN checked against its check digits.
- **E-invoices:** the offline SdI rules listed above.

All files are in `out/`:
- `documents.csv` and `lines.csv`
- one `.json` (extracted data) and one `.check.json` (check result) per purchase document

The e-invoice data is in `.docdata/*.fatturapa.json`.
