# Blind test protocol - doc-extractor v1.0.0

Frozen skill: `benchmarks/FREEZE_v1.0.0` (zip sha256 + git commit). The skill is not changed during the test.

## Cases (chosen by a separate selector agent that never sees the skill)

- **Part P - PDF invoices.** Real-world e-invoice PDFs from public corpora that embed their own machine-readable
  XML (ZUGFeRD / Factur-X / XRechnung). The embedded XML is the ground truth; the selector **removes the
  attachment** before handing the PDF over, so the arms only see the printed page. Not used: invoice2data,
  simevo (used in development).
- **Part F - FatturaPA files.** Valid public FatturaPA files from repositories not used in development, plus copies
  where the selector plants exactly one error each (a sum, a VAT amount, a line total, a missing Natura, a
  generic Natura, a wrong CodiceDestinatario length, a wrong P.IVA check digit...) or none. The labels say which.
- Case files get neutral names (`p01.pdf`, `f01.xml`). Labels go to `sealed/labels.json`, whose sha256 is written to
  `LABELS_HASH.txt` before any arm runs.

## Arms (same model, same task text, separate agents, no access to labels or to each other)

- **skill**: has the frozen skill folder and must follow SKILL.md.
- **baseline**: same task, no skill (may use Python and any library it installs).

Task: "Extract each PDF invoice to JSON (number, issue date, supplier name, supplier VAT ID, currency, net total,
VAT total, total; each field marked confident or flagged for review). For each FatturaPA file say whether SdI would
reject it and why."

## Scoring (`score.py`, written before the runs)

- P: per field, correct / wrong-but-flagged / **wrong and not flagged (silent error)** / missing-and-flagged.
  Amounts must match to the cent; dates exactly; IDs ignoring spaces.
- F: a planted error counts as caught if the arm says "would be rejected" and names the problem (code or plain
  words); a clean file counts as a false alarm if called rejected. Warnings on clean files are not false alarms.
- Headline numbers: silent errors (P), caught errors and false alarms (F).
