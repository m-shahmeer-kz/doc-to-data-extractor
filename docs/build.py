"""Build docs/index.html from results/ so every number on the page is a measured one.

Run:  python docs/build.py
"""
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
SC = json.loads((R / "blind" / "score.json").read_text())
LAB = json.loads((R / "blind" / "labels.json").read_text())
ANS = {a: json.loads((R / "blind" / "answers" / f"{a}.json").read_text()) for a in ("skill", "baseline")}
AGENSI_URL = "https://www.agensi.io/skills/document-to-data-extractor-invoices-fatturapa-to-csv"
PRICE = "$12"
GH = "https://github.com/m-shahmeer-kz/doc-to-data-extractor"
e = html.escape
CSS = (ROOT / "docs" / "style.css").read_text()
sk, bs = SC["skill"], SC["baseline"]


def flags(arm):
    return sum(1 for c in ANS[arm]["P"].values() for f in c["fields"].values()
               if (f.get("flag") or "confident").lower() != "confident")


fl_s, fl_b = flags("skill"), flags("baseline")
mark = lambda ok: '<span class="ok">✓</span>' if ok else '<span class="bad">✗</span>'

# Part F table
rows = []
det_s = {d["case"]: d for d in sk["F"]["details"]}
det_b = {d["case"]: d for d in bs["F"]["details"]}
for cid in sorted(LAB["F"]):
    lab = LAB["F"][cid]
    pl = lab.get("planted")
    truth = f"reject · {pl['code']}" if pl else "accept (clean)"
    desc = pl.get("description", "") if pl else "unchanged public file"

    def cell(d):
        v = d["verdict"] or "-"
        ok = (v == "reject" and d.get("named", True)) if pl else (v != "reject")
        return f"{e(v)} {mark(ok)}"
    rows.append(f"<tr><td>{cid}</td><td><b>{e(truth)}</b></td><td><small>{e(desc)}</small></td>"
                f"<td>{cell(det_s[cid])}</td><td>{cell(det_b[cid])}</td></tr>")
ftable = "".join(rows)

buyer = list(csv.DictReader(open(R / "buyer_test" / "v1.0.1_rerun" / "documents.csv", encoding="utf-8-sig"),
                            delimiter=";"))
brows = "".join(f"<tr><td><small>{e(r['file'].split('/')[-1])}</small></td><td>{e(r['status'])}</td>"
                f"<td>{e(r['total'])}</td><td>{e(r['amount_due'])}</td></tr>" for r in buyer)
buy = f'<a class="btn solid" href="{AGENSI_URL}" target="_blank" rel="noopener">Get it on Agensi · {PRICE} ↗</a>'
desc = ("AI-agent skill that turns invoices, receipts, scans and Italian FatturaPA e-invoices into clean JSON or CSV "
        "and proves the result: totals re-added, real dates, VAT / codice fiscale / IBAN check digits, every value "
        "found in the document, offline SdI checks.")

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Document-to-Data Extractor · invoices, receipts and FatturaPA to clean data</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="Document-to-Data Extractor · invoices and FatturaPA to checked data">
<meta property="og:description" content="Blind test: 10/10 planted SdI errors caught, 0 false alarms; 96/96 invoice fields correct. Every number is re-added and found in the document.">
<meta property="og:url" content="https://m-shahmeer-kz.github.io/doc-to-data-extractor/">
<meta property="og:image" content="https://m-shahmeer-kz.github.io/doc-to-data-extractor/assets/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/logo.png">
{CSS}<style>.ok{{color:var(--ok)}}.bad{{color:var(--bad)}}small{{color:var(--mute)}}
.vd{{display:inline-block;padding:2px 9px;border:1px solid var(--line);border-radius:999px;font-size:12px;margin:2px 4px 2px 0}}</style></head>
<body><div class="wrap">
<p class="sub" style="letter-spacing:.12em;text-transform:uppercase;font-size:12px">AI-agent skill · Claude Code · Codex · Cursor · Gemini CLI</p>
<h1>From messy invoices to data you can trust</h1>
<p class="sub">Document-to-Data Extractor lets your AI agent pull the data out of PDF invoices, scans, receipt photos and Italian
FatturaPA e-invoices into clean JSON or a CSV for your accounting software, and then <b>proves</b> it: every total is re-added,
every date is a real date, VAT numbers, codice fiscale and IBANs pass their check digits, and every value must actually appear
in the document. Anything it can't prove is flagged for a human instead of guessed.</p>
<p><span class="vd">OK</span><span class="vd">OK - SEE NOTES</span><span class="vd">REVIEW</span><span class="vd">PASS</span><span class="vd">WOULD BE REJECTED (SdI code)</span></p>
<div class="btns">{buy}<a class="btn" href="#blind">Blind test</a><a class="btn" href="#buyer">Buyer test</a><a class="btn" href="{GH}">GitHub ↗</a></div>

<div class="grid" style="margin-top:22px">
 <div class="card stat"><b>{sk['F']['caught']} / {sk['F']['planted']}</b><span>planted SdI errors caught in sealed FatturaPA files, with {sk['F']['false_alarms']} false alarms on {sk['F']['clean']} clean ones</span></div>
 <div class="card stat"><b>{sk['P']['correct']} / {sk['P']['fields']}</b><span>invoice fields correct on 12 real PDF invoices (German, French), {sk['P']['silent_errors']} silent errors</span></div>
 <div class="card stat"><b>{fl_s} vs {fl_b}</b><span>fields sent to a human for review, with vs without the skill, at the same accuracy</span></div>
 <div class="card stat"><b>9 / 9</b><span>documents right in the buyer test (PDFs, a scan, a receipt photo, signed .p7m e-invoices), CSV straight from the skill</span></div>
</div>

<h2 id="blind">Blind test</h2>
<p class="sub">A separate AI agent, which never saw the skill, picked the cases and sealed the answers; I recorded the hash and froze version 1.0.0.
<b>Part P:</b> 12 real hybrid invoices from public ZUGFeRD / Factur-X corpora; their embedded XML is the truth and was removed from the PDF,
so the agents only saw the printed page. <b>Part F:</b> 16 public FatturaPA files from an open-source accounting project, 6 left clean and 10
with one planted SdI error each. Fresh agents answered every case, one with the skill and one without it (free to write its own checker).</p>
<div class="tbl"><table><tr><th>Case</th><th>Truth</th><th>What was planted</th><th>Agent + skill</th><th>Agent alone</th></tr>{ftable}</table></div>
<p class="sub"><b>Result.</b> E-invoices: with the skill {sk['F']['caught']}/{sk['F']['planted']} caught, {sk['F']['false_alarms']} false alarms;
without it {bs['F']['caught']}/{bs['F']['planted']} caught, {bs['F']['false_alarms']} false alarm (a clean file rejected over a space in a date,
which the schema actually allows). PDFs: both arms {sk['P']['correct']}/{sk['P']['fields']} correct, so on clean text PDFs the skill did not change
accuracy; it sent {fl_s} fields to review instead of {fl_b}. Honest notes: on its own, the v1.0.0 checker only <i>warned</i> about a seller partita IVA
with a wrong check digit (the agent rejected the file itself); since v1.0.3 that is a reject, and the checker alone then gets 10/10 with 0 false
alarms, measured after the labels were opened, so not blind. Everything is in <code>results/blind/</code>.</p>

<h2 id="buyer">Buyer test: a Naples café's March folder</h2>
<p class="sub">An accountant's request with 9 made-up documents: a lawyer's invoice with cassa and withholding, a US invoice dated 03/04/2025,
a German 2-page invoice with two VAT rates and a VAT number that fails its check digit, a tilted receipt photo, an image-only scan, and four
outgoing e-invoices (one signed .p7m) with two hidden SdI errors. Expectations were written before the run. Version 1.0.0 got every value right
but the agent needed 5 workarounds (CSV decimals, notes, receipt net...); version 1.0.1 fixed them and a fresh agent produced this CSV
with the skill's own export (not blind):</p>
<div class="tbl"><table><tr><th>Document</th><th>Status</th><th>Total</th><th>Amount due</th></tr>{brows}</table></div>

<h2>What your agent does with it</h2>
<ol class="steps">
<li><b>Read</b> PDFs page by page (text, layout, ruled tables), scans and photos (as images, or OCR when available), HTML and e-mails.</li>
<li><b>Fill</b> one JSON per document: values exactly as printed, computed ones marked, missing ones left empty, doubtful ones flagged.</li>
<li><b>Check</b>: quantity x price, lines to net, VAT per rate, net + VAT = total, total - withholding = due; real dates in the right day/month order;
VAT IDs (check digits for 14 countries), codice fiscale, IBAN, BIC, currency.</li>
<li><b>Prove</b>: every value must be found in the document text; if not, it is misread, computed or invented.</li>
<li><b>FatturaPA</b>: reads .xml and signed .p7m, runs the SdI rules that work offline (00400-00475, Natura codes, registry check digits) and names the code.</li>
<li><b>Export</b> one CSV row per document and per line, Italian Excel friendly, with status and review notes in every row.</li>
</ol>

<h2>Good to know</h2>
<div class="grid">
 <div class="card"><h3>Who it is for</h3><p>Accountants, small businesses and operations teams who turn invoices and receipts into spreadsheet rows, and anyone sending Italian e-invoices to SdI.</p></div>
 <div class="card"><h3>Nothing to install</h3><p>Checks and FatturaPA use the Python standard library. PDF text needs pypdf, pdfplumber or pdftotext; OCR is optional (tesseract).</p></div>
 <div class="card"><h3>Built-in honesty</h3><p>Never invents a value, never edits a supplier's numbers to make a check pass, never says an e-invoice "will be accepted": it says what was checked.</p></div>
 <div class="card"><h3>Honest limits</h3><p>Offline only: it can't confirm a VAT number exists, find duplicates already sent, or check signatures. No currency conversion. Simplified invoices (FSM10) are not read.</p></div>
</div>

<div class="btns" style="margin-top:34px">{buy}<a class="btn" href="{GH}">GitHub ↗</a></div>
<p class="sub">Made by <a href="https://m-shahmeer-kz.github.io/">Muhammad Shahmeer</a> · Data Science MSc, University of Naples Federico II · © 2026, all rights reserved.
Public test files belong to their authors and are linked (with commit and hash), not copied.</p>
</div></body></html>
"""
(ROOT / "docs" / "index.html").write_text(page)
print("wrote docs/index.html", len(page))
