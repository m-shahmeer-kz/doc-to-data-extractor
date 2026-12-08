# Blind test results - doc-extractor v1.0.0 (frozen) vs no skill

Labels sealed before the runs (sha256 c0d52934...82a, `sha256sum -c LABELS_HASH.txt` passes). Same model, same
task, separate agents. Scorer written before the runs; after the runs it was amended only to read the selector's
label field names (`seller_name`, `seller_vat_id`, `grand_total`) and its "accept either sign" note for the credit
note (pre-run copy: `score_v0_prerun.py`). Both arms scored by the same script.

## Part P - 12 real PDF invoices (ZUGFeRD/Factur-X corpora, embedded XML removed, XML = truth)

| | with skill | without skill |
|---|---|---|
| Fields correct | **96/96** | **96/96** |
| Silent errors (wrong and not flagged) | 0 | 0 |
| Fields sent to human review | **8** | 16 |

Honest reading: on clean, text-based PDFs a strong model already extracts these 8 fields correctly; the skill did
not change accuracy here. It halved the review load (every flag was on a correct value; both arms flagged the
same real issues: a VAT ID that fails its check digit printed on 4 invoices, two different VAT IDs on one page, a
GBP/EUR note, a month-first date on a French invoice).

## Part F - 16 FatturaPA files (6 clean, 10 with one planted SdI error)

| | with skill | without skill |
|---|---|---|
| Planted errors caught (and named) | **10/10** | **10/10** |
| False alarms on clean files | **0/6** | 1/6 |

The baseline wrote its own XSD-based checker and rejected a clean file because of a trailing space in a date
(XSD dates collapse whitespace, so it is valid). The skill arm made no false alarm.

**Checker alone (no agent judgment), same 16 files:** v1.0.0 caught 9/10 with 0 false alarms - it only *warned*
about a seller partita IVA with a wrong check digit (the agent rejected it on its own). Since v1.0.3 a wrong
check digit on an Italian P.IVA or codice fiscale is a reject (it cannot exist in the registry): 10/10, 0 false
alarms. This last figure was measured after the labels were opened, so it is a regression check, not a blind result.
