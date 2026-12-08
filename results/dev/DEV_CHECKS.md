# Development checks (not the blind test)

These files were used while building v1.0.0, so they are **not** used in the blind or buyer tests.

| Set | Source | Result |
|---|---|---|
| FatturaPA official samples (7 files, 9 invoices) | simevo/fattura-elettronica-json `samples/` (Agenzia delle Entrate examples) | 6 files pass with warnings (the examples use the placeholder P.IVA 01234567890 and CF 09876543210, which fail their check digits). FPR03 body 1 flagged **00422**: lines add up to 25.00 but ImponibileImporto is 27.00 - a real inconsistency in the published sample. |
| FatturaPA broken files (20) | simevo `invalid/` | 19/19 broken files caught (18 rejected with a reason, 1 not well-formed). The 20th (`IT01234567890_FPR01.xml`) is byte-identical to the valid sample and passes, which is correct. |
| Hostile XML (8) | simevo `malicious/` | billion laughs, recursive / external entities: refused before parsing (DOCTYPE/ENTITY). Non-FatturaPA roots refused. 2 MB "jumbo" files read normally. |
| Random generated FatturaPA (10) | simevo `random/` | all read without crashing; every broken code, date, sum and missing field reported. |
| Signed .p7m | own fixtures (openssl cms: DER, base64, streamed BER) | first version **failed** (picked up bytes from the signature); fixed, all three now read. |
| PDF invoices (10 PDFs + 1 image) | invoice2data `tests/compare` | text extracted from all PDFs; expected values found in the text except: values the invoice2data templates add as fixed strings (not printed in the PDF, correctly not found), a service-period start date (derived, correctly not found), and "August 3 , 2014" (space before comma) - **fixed**. |
| Planted errors | QualityHosting extraction with a wrong total, IBAN digit, impossible date, wrong invoice number | 4/4 caught (3 errors + 4 "not in the document" flags); clean version: OK, 42/42 values found, 9/9 sums pass. |
| ID checks vs python-stdnum | VAT IT/DE/FR/NL/BE/PT/AT/PL/DK/FI/SE/LU/ES, codice fiscale, IBAN | 0 disagreements |
| Day/month order | unit test | dotted dates are always day-first; with the supplier's country a swapped 03/04 is now caught (found by the test suite). |
