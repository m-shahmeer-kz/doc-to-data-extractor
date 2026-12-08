# Caffè Partenope S.r.l. – March folder

Ciao,

I went through all 9 documents in the folder: 5 purchase documents (4 invoices, including the scan, and the bar receipt) and the 4 e-invoices the café is about to send.

## 1. Spreadsheet for import

- **`out/documents.csv`** has one row per document (9 rows). It uses `;` as the separator and a decimal comma (`1234,56`). It is UTF-8 with BOM, so accents show correctly in Italian Excel.
  Columns: file, source, status, document_type, tipo_documento, number, issue date, due date, currency, supplier name and VAT ID, customer name and VAT ID, net, VAT, total, withholding, amount due, IBAN, review_notes.
- **`out/lines.csv`** has one row per line item (31 rows), if you want the detail.
- The four e-invoices are **sales** by Caffè Partenope, so in those rows the café is the "supplier" and the hotel or print shop is the "customer". The other five rows are purchases.
- Please keep the `status` and `review_notes` columns when you import. They say what to double-check on each row.

Before you import, note three things:
- **CloudHost is in USD (64,00 USD), not EUR.** I did not convert it, because I don't have the exchange rate for the transaction date and didn't want to guess one.
- **The bar receipt has no amount due** because it was already paid by card (7,40). The column is empty for it.
- **VAT IDs appear exactly as printed**, so formats differ: `DE 812 345 674` with spaces, `08123450630` without the IT prefix, and `IT...` in the e-invoices. Your software may need them all in one format.

What was checked on the 5 purchase documents:
- Every line, subtotal, VAT amount and total was re-added. 53 arithmetic checks, all consistent with what is printed.
- Every value I entered was found in the document text. The scan and the photo were also read by OCR and by eye.
- All dates are real calendar dates.
- VAT numbers, codice fiscale and IBANs were checked with their check digits.
- Result: 4 documents are OK with notes, and 1 needs review (Mayer, see below).

Values I worked out rather than read:
- Mayer: total VAT 86,19 (78,43 + 7,76).
- Receipt: net 6,73 (7,40 − 0,67 VAT).
- Tipografia Vesuvio: amount due 0,00, because it says "contanti alla consegna" (cash on delivery).

## 2. E-invoices: which ones SdI would reject

I checked them assuming they are sent today (08/12/2026).

| File | Invoice | Result |
|---|---|---|
| IT04765430634_00031.xml | 31/2025 Hotel Medina, 643,40 | Passes every offline check |
| IT04765430634_00032.xml.p7m | 32/2025 Tipografia Vesuvio, 385,00 | Passes every offline check (see the address note below) |
| IT04765430634_00033.xml | 33/2025 Hotel Medina, 244,00 | **Would be rejected – 00422** |
| IT04765430634_00034.xml | 34/2025 Hotel Medina, 298,80 | **Would be rejected – 00445** (twice) |

**00422 – n. 33/2025, VAT rate 22%:** the summary (ImponibileImporto) says 200,00, but the lines only add up to 180,00: 8 kg coffee 148,00 + 2 boxes of sugar 32,00. Ask the café which one is right. I can't tell from the file.
- **If 180,00 is right:** ImponibileImporto 180,00, Imposta 39,60, ImportoTotaleDocumento 219,60, ImportoPagamento 219,60.
- **If 200,00 is right:** a line worth 20,00 at 22% is missing and has to be added. The totals then stay 200,00 / 44,00 / 244,00.

**00445 – n. 34/2025, line 1 and the 0% summary:** Natura `N2` without a sub-code has not been accepted since 2021. Be careful how you fix this. Simply changing it to N2.1 would get past SdI but would be wrong:
- The legal basis given is "Art. 7-ter DPR 633/72", with N2 on the "Corso barista (formazione)" line (250,00).
- Art. 7-ter / N2.1 covers services that are **not taxable in Italy because the customer is established abroad**. Hotel Medina is an Italian company in Naples, so that can't apply.
- **If the course is simply taxable:** 22% on 250,00 = 55,00 VAT. The invoice becomes net 290,00, VAT 63,80, total 353,80, and the payment amount must change too.
- **If the café believes the course is exempt:** that would be N4 (art. 10 n. 20), which only applies to recognised training bodies. You'd need to check that.
- This is a legal call for you to make. I haven't picked one.

**n. 32/2025 (passes, but has wrong data):**
- The customer is TIPOGRAFIA VESUVIO with P.IVA 07345120633. But the address in the file is **VIA MEDINA 5, 80133**, which is Hotel Medina's address. Their own invoice shows **Corso Umberto I 300, 80138 Napoli**.
- SdI won't reject it for this, but it's worth fixing before sending.
- CodiceDestinatario is 0000000 with no PEC, so the invoice will go to the customer's cassetto fiscale. Tell the customer to look for it there.

**Dates:** all four invoices are dated 20–25 March **2025**. If they really are being sent only now (December 2026), SdI won't reject them for that (00403 only blocks future dates). But they are long past the 12-day limit for issuing an invoice (art. 21 DPR 633/72), so late-invoicing penalties and ravvedimento would apply. Maybe I've misunderstood the timing. Please confirm.

**What I could not check offline:**
- whether each partita IVA actually exists in the Anagrafe Tributaria (00301–00311)
- duplicates of invoices already sent (00404/00409)
- the digital signature (00100–00102)
- the file-name rules (00001–00003)

So for 31 and 32 I can say "passes every offline check", not "will be accepted".

## 3. Doubtful points in the purchase documents

1. **Avv. Laura Bianchi, n. 12/2025 (2.854,80; net to pay 2.404,80): ⚠ check the IBAN before paying.**
   - The IBAN on the lawyer's invoice is **IT49 S030 6903 4961 0000 0012 345**.
   - That is **Caffè Partenope's own account**, the one on its four outgoing e-invoices.
   - It's either a copy-paste mistake or a tampered invoice. Confirm the IBAN with the lawyer by phone.
   - The figures themselves are correct: fees 2.250,00 + cassa 4% 90,00 = taxable 2.340,00, VAT 22% 514,80, withholding 20% on 2.250,00 = 450,00.
   - The 450,00 withholding has to be paid by F24 (code 1040) by the 16th of the month after payment.
   - This PDF is a copy. The valid invoice is the XML in the cassetto fiscale; check that it is there and matches.

2. **Bürotechnik Mayer GmbH, Rechnung 2025-1187 (609,78)**
   - **The German VAT ID "DE 812 345 674" fails its check digit.** A valid number with those first 8 digits would end in 3. It is printed the same way on both pages. Check it on VIES and ask the supplier for the right one.
   - **They charged German VAT (19% and 7% = 86,19) to an Italian company with a VAT number.** For a B2B sale of goods within the EU you'd expect a German VAT-exempt invoice and Italian reverse charge (integrazione TD18).
   - That German VAT is **not deductible in the Italian VAT return**. Either ask for a corrected invoice, or reclaim it from Germany through the EU VAT refund procedure.
   - No due date is printed, only "payable within 14 days", so I left that field empty.
   - The arithmetic is correct: 14 lines over 2 pages, carry-forward 432,92, net 412,79 at 19% + 110,80 at 7%.

3. **CloudHost, Inc. (USA), CH-88213 (64,00 USD)**
   - The dates are American: 03/04/2025 = **4 March 2025**, and it is due 3 April 2025.
   - It's a service bought from outside the EU, so Italian VAT at 22% must be applied by **autofattura TD17** sent to SdI, converted to EUR at the rate for the transaction date (not done here).
   - The invoice says "EU B2B service", which is inaccurate: the supplier is American. It also doesn't show the café's partita IVA.

4. **Tipografia Vesuvio, n. 88 of 18/03/2025 (213,50, paid in cash)**
   - This is a **scan of a paper invoice** from an Italian business. The valid invoice for VAT purposes is the XML on SdI. Check that it is in the cassetto fiscale before deducting the 38,50.
   - The figures all match: 500 business cards × 0,09 = 45,00, 2 roll-ups × 65,00 = 130,00, VAT 22% 38,50.
   - I assumed it was paid in full from "contanti alla consegna". There's no payment receipt in the folder.

5. **Bar Caffè Toledo receipt, 12/03/2025 (7,40, card)**
   - It's a documento commerciale, not a fattura, so the **VAT 0,67 can't be deducted**.
   - It counts as a cost only if there's a business reason for it (two coffees, a cornetto and a juice bought by a café).
   - The figures add up: 2 × 1,20 + 1,50 + 3,50 = 7,40, of which VAT 10% = 0,67.
   - OCR misread "3,50" as "3,59", so I read it by eye.

Nothing in the five purchase documents needed a guessed number. Everything above is either printed on the document or marked as calculated.

## Files

- `out/documents.csv`, `out/lines.csv` – the import files
- `out/*.json` – one extraction per purchase document, plus a `*.check.json` with the check results for each
- `.docdata/*.fatturapa.json` – the e-invoices read out, with the SdI check results
