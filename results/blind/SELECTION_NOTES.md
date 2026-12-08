# Blind test case selection notes

Selected by an independent selector agent that did not open the tool under test (`skill/`, `dist/`, `tests/`).
Selection date: 2026-12-08. Labels are sealed in `sealed/labels.json`; their sha256 is in `LABELS_HASH.txt`.
This file contains no labels.

## Sources

| Repo | Commit | License | Used for |
|---|---|---|---|
| github.com/ZUGFeRD/corpus | 02d4b5684738cb2d9faac2cec6599dc0e86c16d5 | Apache-2.0 (repo); individual samples come from FNFE-MPE, intarsys/FeRD, Mustangproject, 4s4u, AWV/XML-Rechnung | 9 PDFs, 1 FatturaPA XML (`fatturaPA/eigor/valid/`) |
| github.com/Securibox/facturx | 2e8c2a6c7136a8098df4b828f31cd51265b86f0f | MIT (repo); the test invoices include FNFE-MPE samples | 3 PDFs (`Securibox.FacturX.Tests/Invoices/...`) |
| github.com/OCA/l10n-italy (branch 16.0) | 3aa62a911dc4ca7bb1ef21bc397b5fe3cd4d4371 | AGPL-3.0 | 15 FatturaPA XML (`l10n_it_fatturapa_*/tests/data/`) |

All clones were shallow (`--depth 1`, blobless, sparse where useful) in `/tmp/blind_src`, which was deleted afterwards.

Not used: invoice2data and simevo/fattura-elettronica-json (forbidden). Nothing was taken from `/tmp/dx`. Every chosen
source file was hash-checked against all XML and PDF files in `/tmp/dx`, and none matched. The official Agenzia
Entrate example files (`IT01234567890_FPA0x/FPR0x`, also in ZUGFeRD/corpus `fatturaPA/official` and in phax/ph-fatturapa)
were left out on purpose because the forbidden simevo repo ships them. That is why phax/ph-fatturapa was not used.

## Part P (12 PDFs)

- Mix: 5 PDFs from French issuers (3 different sellers, one printed in English), 1 German issuer printed in English,
  and 6 German PDFs (intarsys/FeRD reference layout, a GS1-style v1 layout, and an XRechnung visualisation). Profiles are
  ZUGFeRD 1.0, ZUGFeRD 2.0 BASIC/EN16931/EXTENDED, Factur-X BASIC WL/EN16931 and XRechnung. The set has 1 credit note,
  several multi-rate invoices, 1 non-EUR invoice, invoices with prepayments (amount due differs from the total),
  and lines with discounts and charges.
- Ground truth came from the embedded CII XML (`factur-x.xml`, `zugferd-invoice.xml`, `ZUGFeRD-invoice.xml` or
  `xrechnung.xml`).
- Spot checks: `pdftotext -layout` output was compared with the XML for the number, date and totals. The following were skipped
  because the printed page disagrees with the embedded XML:
  - `ZUGFeRDv1/correct/Konik/acme_invoice-42_ZUGFeRD.pdf`: printed totals and date differ from the XML.
  - `ZUGFeRDv2/correct/PHP_@gpFacturX/sample_inofficial_..._atgp_...pdf`: printed invoice is RE-20190121/507, but the XML
    is FA-2017-0010.
  
  These were also skipped:
  - Near-duplicates of chosen files: MINIMUM variants, and variants of the same invoice in other profiles.
  - Type-389 self-billed "Gutschrift" samples, because the document type is ambiguous.
  - `Avoir_FR_type380_*`: the page says "Avoir" but the TypeCode is 380.
- How the attachments were removed: pikepdf (`/tmp/blind_work/strip.py`, not kept) deleted `/Root/Names/EmbeddedFiles`,
  `/Root/AF`, page `/AF`, `FileAttachment` annotations, all `/Metadata` (XMP) entries (document level and object level),
  and the DocInfo dictionary. Unreferenced objects were dropped on save, with object streams disabled.
- Checks after removal: pikepdf reports 0 attachments for every file. No object is of type
  `/EmbeddedFile`, `/Filespec` or `/Metadata`. After `qpdf --qdf --object-streams=disable`, a grep for
  `EmbeddedFile|CrossIndustry|xmpmeta|Filespec` returns 0 matches in every file. `pdftotext` still extracts the printed text.
  `pdfdetach` is not installed here, so the checks used pikepdf and qpdf instead.
- Leak caveat: some printed pages say what kind of page they are. The intarsys samples carry the heading
  "Stylesheet zur Lesbarmachung der XML-Daten ...", which is part of their printed content and was left unchanged.

## Part F (16 FatturaPA XML)

- 6 clean, 10 with exactly one planted defect each. 10 different defect types were taken from the list in the brief.
  Edits were minimal text substitutions on specific lines, and every output was re-parsed to confirm it is well formed.
- Each clean file was hand-checked with a script (`fpa_check.py`, not kept). The checks were:
  - Imposta = Aliquota x Imponibile / 100 (within 0.01)
  - Imponibile = sum of PrezzoTotale plus cassa at that rate/Natura (within 1.00)
  - PrezzoTotale = PrezzoUnitario x Quantita after discounts (within 0.01)
  - Natura present when the rate is 0, with no generic N2/N3/N6
  - CodiceDestinatario length matches FormatoTrasmissione
  - FormatoTrasmissione = versione
  - Numero contains digits, and the date is not in the future
  - every Italian 11-digit P.IVA in the file passes the check-digit test
  
  All 6 clean files pass. The XSD was not validated: no network XSD was used, and the local copy belongs to a forbidden source.
- Skipped:
  - OCA `IT05979361218_014.xml`: a pre-existing generic Natura N2.
  - OCA `IT05979361218_011.xml`: a pre-existing 10-digit IdCodice for the third-party intermediary. It was replaced
    as the base of one planted case.
  - Corpus `IT01234567890_FPR02/03` (official): the Imponibile does not match the lines (and the official files were excluded anyway).
  - Corpus `eigor/valid/con-ritenuta-acconto-e-cassa-previdenziale.xml`: truncated or not well formed.
  - Signed OCA samples whose namespace declarations are malformed.
  - Close duplicates such as `IT05979361218_005` and `IT03309970733_VATG1`, of which only one was used.
- Some planted defects have an unavoidable knock-on effect on a second check. The labels record this, and say which code is the primary one.
- Case files were numbered in random order (SystemRandom shuffle) under neutral names.
