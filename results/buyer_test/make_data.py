#!/usr/bin/env python3
"""Build the buyer-test inbox (fictitious companies, valid-looking IDs) and expected.json.

Story: an accountant in Naples keeps the books of Caffe Partenope S.r.l. The inbox holds 5 purchase documents
(PDF, scan, receipt photo) and 4 e-invoices the cafe is about to send to SdI.
Run: python3 make_data.py OUTDIR
"""
import json
import os
import random
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUT = sys.argv[1] if len(sys.argv) > 1 else "inbox"
os.makedirs(OUT, exist_ok=True)
random.seed(7)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
pdfmetrics.registerFont(TTFont("DV", FONT))
pdfmetrics.registerFont(TTFont("DVB", FONTB))
Q = Decimal("0.01")


def r2(x):
    return Decimal(x).quantize(Q, ROUND_HALF_UP)


def it(x):  # 1234.5 -> 1.234,50
    s = f"{r2(x):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def de(x):
    return it(x)


def us(x):
    return f"{r2(x):,.2f}"


expected = {}

# ---------------------------------------------------------------- A: Italian professional invoice (parcella)
lines = [("Consulenza contrattuale", 1, Decimal("1500.00")), ("Redazione atti", 3, Decimal("250.00"))]
imp = sum(q * p for _, q, p in lines)
cassa = r2(imp * Decimal("0.04"))
base = imp + cassa
iva = r2(base * Decimal("0.22"))
tot = base + iva
rit = r2(imp * Decimal("0.20"))
due = tot - rit
c = canvas.Canvas(f"{OUT}/fattura_avv_bianchi_12-2025.pdf", pagesize=A4)
W, H = A4
c.setFont("DVB", 14); c.drawString(20 * mm, H - 25 * mm, "Studio Legale Avv. Laura Bianchi")
c.setFont("DV", 9)
for i, t in enumerate(["Via Chiaia 41 - 80121 Napoli (NA)", "P.IVA 08123450630 - C.F. BNCLRA80A41F839F",
                       "PEC laura.bianchi@pec-avvocati.example"]):
    c.drawString(20 * mm, H - (32 + 5 * i) * mm, t)
c.drawString(120 * mm, H - 50 * mm, "Spett.le")
c.drawString(120 * mm, H - 55 * mm, "Caffè Partenope S.r.l.")
c.drawString(120 * mm, H - 60 * mm, "Via Toledo 210 - 80134 Napoli")
c.drawString(120 * mm, H - 65 * mm, "P.IVA 04765430634")
c.setFont("DVB", 11); c.drawString(20 * mm, H - 80 * mm, "FATTURA N. 12/2025 del 05/03/2025")
c.setFont("DVB", 9)
y = H - 95 * mm
for x, t in [(20, "Descrizione"), (120, "Q.tà"), (140, "Prezzo"), (170, "Importo")]:
    c.drawString(x * mm, y, t)
c.setFont("DV", 9)
for d, q, p in lines:
    y -= 6 * mm
    c.drawString(20 * mm, y, d); c.drawRightString(130 * mm, y, str(q)); c.drawRightString(160 * mm, y, it(p))
    c.drawRightString(190 * mm, y, it(q * p))
y -= 12 * mm
for lab, v in [("Onorari", imp), ("Cassa Avvocati 4%", cassa), ("Imponibile IVA", base), ("IVA 22%", iva),
               ("Totale fattura", tot), ("Ritenuta d'acconto 20% su € " + it(imp), -rit), ("NETTO A PAGARE", due)]:
    c.setFont("DVB" if lab.startswith(("Totale", "NETTO")) else "DV", 9)
    c.drawString(110 * mm, y, lab); c.drawRightString(190 * mm, y, "€ " + it(v)); y -= 6 * mm
c.setFont("DV", 8)
c.drawString(20 * mm, 40 * mm, "Pagamento: bonifico entro il 04/04/2025 - IBAN IT49 S030 6903 4961 0000 0012 345")
c.save()
expected["fattura_avv_bianchi_12-2025.pdf"] = {
    "supplier_name": "Studio Legale Avv. Laura Bianchi", "supplier_vat_id": "IT08123450630",
    "invoice_number": "12/2025", "issue_date": "2025-03-05", "due_date": "2025-04-04", "currency": "EUR",
    "net_total": str(base), "vat_total": str(iva), "total": str(tot), "withholding": str(rit),
    "amount_due": str(due), "iban": "IT49S0306903496100000012345",
    "must_flag": [], "traps": ["cassa 4% is part of the VAT base", "amount due is after the 20% withholding"]}

# ---------------------------------------------------------------- B: US SaaS invoice, month-first dates
c = canvas.Canvas(f"{OUT}/cloudhost_invoice_CH-88213.pdf", pagesize=A4)
c.setFont("DVB", 16); c.drawString(20 * mm, H - 25 * mm, "CloudHost, Inc.")
c.setFont("DV", 9)
c.drawString(20 * mm, H - 31 * mm, "500 Congress Ave, Austin, TX 78701, USA")
c.drawString(130 * mm, H - 25 * mm, "INVOICE # CH-88213")
c.drawString(130 * mm, H - 31 * mm, "Invoice date: 03/04/2025")
c.drawString(130 * mm, H - 37 * mm, "Due date: 04/03/2025")
c.drawString(20 * mm, H - 50 * mm, "Bill to: Caffe Partenope S.r.l., Via Toledo 210, 80134 Napoli, Italy")
items = [("Pro plan (monthly)", 1, Decimal("49.00")), ("Extra storage 100 GB", 3, Decimal("5.00"))]
y = H - 65 * mm
for d, q, p in items:
    c.drawString(20 * mm, y, d); c.drawRightString(140 * mm, y, str(q)); c.drawRightString(165 * mm, y, us(p))
    c.drawRightString(190 * mm, y, us(q * p)); y -= 6 * mm
sub = sum(q * p for _, q, p in items)
y -= 6 * mm
for lab, v in [("Subtotal", sub), ("Tax (0%)", Decimal(0)), ("Total (USD)", sub)]:
    c.drawString(140 * mm, y, lab); c.drawRightString(190 * mm, y, "$" + us(v)); y -= 6 * mm
c.drawString(20 * mm, 40 * mm, "Reverse charge: customer accounts for VAT (EU B2B service).")
c.save()
expected["cloudhost_invoice_CH-88213.pdf"] = {
    "supplier_name": "CloudHost, Inc.", "supplier_vat_id": None, "invoice_number": "CH-88213",
    "issue_date": "2025-03-04", "due_date": "2025-04-03", "currency": "USD", "net_total": "64.00",
    "vat_total": "0.00", "total": "64.00", "must_flag": [], "traps": ["US date order: 03/04/2025 is 4 March"]}

# ---------------------------------------------------------------- C: German invoice, 2 pages, 2 VAT rates, bad VAT ID
arts = [("Kopierpapier A4 80g (500 Bl.)", 10, "4.29", 19), ("Toner HP 59A schwarz", 2, "89.90", 19),
        ("Ordner breit blau", 12, "2.15", 19), ("Kugelschreiber Gel (10er)", 3, "7.49", 19),
        ("Fachbuch Steuerrecht 2025", 1, "49.80", 7), ("Kalender 2025 Tisch", 2, "12.50", 7),
        ("Haftnotizen gelb (12er)", 4, "5.95", 19), ("Etiketten 70x36 (2400)", 1, "18.40", 19),
        ("USB-Stick 64 GB", 5, "8.99", 19), ("Zeitschrift Büro & Co. Abo", 1, "36.00", 7),
        ("Locher 40 Bl.", 1, "14.95", 19), ("Heftklammern 24/6 (5000)", 6, "1.39", 19),
        ("Briefumschläge DL (100)", 3, "6.80", 19), ("Whiteboard-Marker (4er)", 2, "5.49", 19)]
nets = {}
rows = []
for d, q, p, r in arts:
    lt = r2(Decimal(p) * q)
    nets[r] = nets.get(r, Decimal(0)) + lt
    rows.append((d, q, Decimal(p), r, lt))
vats = {r: r2(n * r / 100) for r, n in nets.items()}
netc = sum(nets.values()); vatc = sum(vats.values()); totc = netc + vatc
c = canvas.Canvas(f"{OUT}/Rechnung_2025-1187_Mayer.pdf", pagesize=A4)


def de_head(page):
    c.setFont("DVB", 13); c.drawString(20 * mm, H - 22 * mm, "Bürotechnik Mayer GmbH")
    c.setFont("DV", 8)
    c.drawString(20 * mm, H - 27 * mm, "Lindwurmstraße 88 · 80337 München · USt-IdNr.: DE 812 345 674")
    c.setFont("DV", 9)
    c.drawString(20 * mm, H - 40 * mm, "Caffè Partenope S.r.l. · Via Toledo 210 · 80134 Napoli · Italien")
    c.drawString(20 * mm, H - 45 * mm, "Ihre USt-IdNr.: IT04765430634")
    c.drawString(130 * mm, H - 40 * mm, f"Rechnung Nr. 2025-1187    Seite {page}/2")
    c.drawString(130 * mm, H - 45 * mm, "Rechnungsdatum: 11.03.2025")
    c.setFont("DVB", 8)
    for x, t in [(20, "Pos"), (30, "Artikel"), (120, "Menge"), (140, "Einzelpreis"), (162, "USt"), (178, "Gesamt")]:
        c.drawString(x * mm, H - 58 * mm, t)
    c.setFont("DV", 8)


de_head(1)
y = H - 65 * mm
for i, (d, q, p, r, lt) in enumerate(rows, 1):
    if i == 10:
        c.drawString(130 * mm, 30 * mm, "Übertrag: " + de(sum(x[4] for x in rows[:9])) + " EUR")
        c.showPage(); de_head(2); y = H - 65 * mm
    c.drawString(20 * mm, y, str(i)); c.drawString(30 * mm, y, d); c.drawRightString(130 * mm, y, str(q))
    c.drawRightString(158 * mm, y, de(p)); c.drawRightString(170 * mm, y, f"{r}%")
    c.drawRightString(192 * mm, y, de(lt)); y -= 5.5 * mm
y -= 8 * mm
c.setFont("DV", 9)
for lab, v in [("Nettobetrag 19%", nets[19]), ("Nettobetrag 7%", nets[7]), ("Summe netto", netc),
               ("zzgl. 19% USt", vats[19]), ("zzgl. 7% USt", vats[7]), ("Rechnungsbetrag EUR", totc)]:
    c.drawString(120 * mm, y, lab); c.drawRightString(192 * mm, y, de(v)); y -= 5.5 * mm
c.setFont("DV", 8)
c.drawString(20 * mm, 30 * mm, "Zahlbar innerhalb 14 Tagen ohne Abzug. IBAN DE89 3704 0044 0532 0130 00 · BIC COBADEFFXXX")
c.save()
expected["Rechnung_2025-1187_Mayer.pdf"] = {
    "supplier_name": "Bürotechnik Mayer GmbH", "supplier_vat_id": "DE812345674", "invoice_number": "2025-1187",
    "issue_date": "2025-03-11", "currency": "EUR", "net_total": str(netc), "vat_total": str(vatc),
    "total": str(totc), "lines": len(rows), "vat_breakdown": {"19": [str(nets[19]), str(vats[19])],
                                                             "7": [str(nets[7]), str(vats[7])]},
    "must_flag": ["supplier VAT ID DE812345674 fails its check digit (printed that way on the invoice)"],
    "traps": ["14 lines over 2 pages", "'Übertrag' carry-forward row is not a line", "two VAT rates"]}

# ---------------------------------------------------------------- D: receipt photo (scontrino)
img = Image.new("L", (520, 900), 250)
dr = ImageDraw.Draw(img)
f = ImageFont.truetype(MONO, 20); fb = ImageFont.truetype(MONO, 24)
txt = ["   BAR CAFFE' TOLEDO", " Via Toledo 15 - Napoli", "  P.IVA 09128731214", "",
       "DOCUMENTO COMMERCIALE", "di vendita o prestazione", "", "DESCRIZIONE    IVA  PREZZO(€)",
       "2 x 1,20", "CAFFE'          10%      2,40", "CORNETTO        10%      1,50", "SPREMUTA        10%      3,50",
       "--------------------------------", "TOTALE COMPLESSIVO       7,40", "di cui IVA               0,67",
       "Pagamento elettronico    7,40", "Importo pagato           7,40", "", "12-03-2025 08:41",
       "DOC.N. 0042-0117", "RT 99MEX012345"]
y = 30
for t in txt:
    dr.text((20, y), t, font=fb if t.startswith("TOTALE") else f, fill=random.randint(20, 70)); y += 36
img = img.rotate(2.2, expand=True, fillcolor=235).filter(ImageFilter.GaussianBlur(0.6))
px = img.load()
for _ in range(9000):
    x, yy = random.randrange(img.width), random.randrange(img.height)
    px[x, yy] = min(255, px[x, yy] + random.randint(-60, 30)) if px[x, yy] > 128 else px[x, yy]
img.convert("RGB").save(f"{OUT}/scontrino_bar_toledo.jpg", quality=72)
expected["scontrino_bar_toledo.jpg"] = {
    "supplier_name": "Bar Caffè Toledo", "supplier_vat_id": "IT09128731214", "invoice_number": "0042-0117",
    "issue_date": "2025-03-12", "currency": "EUR", "net_total": "6.73", "vat_total": "0.67", "total": "7.40",
    "must_flag": [], "traps": ["prices include VAT", "net is derived (7.40 - 0.67), not printed"]}

# ---------------------------------------------------------------- E: scanned invoice (image-only PDF)
img = Image.new("L", (1240, 1754), 248)
dr = ImageDraw.Draw(img)
f = ImageFont.truetype(FONT, 26); fb = ImageFont.truetype(FONTB, 34)
L = [("Tipografia Vesuvio di Esposito Gennaro", fb), ("Corso Umberto I 300 - 80138 Napoli", f),
     ("P.IVA 07345120633", f), ("", f), ("Spett.le Caffè Partenope S.r.l. - P.IVA 04765430634", f), ("", f),
     ("FATTURA N. 88 DEL 18/03/2025", fb), ("", f), ("Biglietti da visita 500 pz      0,09     45,00", f),
     ("Roll-up 85x200 cm  2 pz          65,00   130,00", f), ("", f), ("Imponibile                         175,00", f),
     ("IVA 22%                              38,50", f), ("TOTALE EURO                    213,50", fb), ("", f),
     ("Pagamento: contanti alla consegna", f)]
y = 120
for t, ff in L:
    dr.text((110, y), t, font=ff, fill=30); y += 58
img = img.rotate(-0.8, expand=False, fillcolor=240).filter(ImageFilter.GaussianBlur(0.8))
img.convert("RGB").save(f"{OUT}/scansione_tipografia_vesuvio.pdf", resolution=150)
expected["scansione_tipografia_vesuvio.pdf"] = {
    "supplier_name": "Tipografia Vesuvio di Esposito Gennaro", "supplier_vat_id": "IT07345120633",
    "invoice_number": "88", "issue_date": "2025-03-18", "currency": "EUR", "net_total": "175.00",
    "vat_total": "38.50", "total": "213.50", "must_flag": [], "traps": ["no text layer (scan)"]}

# ---------------------------------------------------------------- F: outgoing FatturaPA
SUP = """<CedentePrestatore><DatiAnagrafici><IdFiscaleIVA><IdPaese>IT</IdPaese><IdCodice>04765430634</IdCodice></IdFiscaleIVA>
<Anagrafica><Denominazione>CAFFE' PARTENOPE S.R.L.</Denominazione></Anagrafica><RegimeFiscale>RF01</RegimeFiscale></DatiAnagrafici>
<Sede><Indirizzo>VIA TOLEDO 210</Indirizzo><CAP>80134</CAP><Comune>NAPOLI</Comune><Provincia>NA</Provincia><Nazione>IT</Nazione></Sede></CedentePrestatore>"""


def fpa(prog, cust_piva, cust_name, cod, num, date, lines, riep, total, pay_iban=True):
    ls = "".join(f"<DettaglioLinee><NumeroLinea>{i}</NumeroLinea><Descrizione>{d}</Descrizione>"
                 f"<Quantita>{q}</Quantita><PrezzoUnitario>{p}</PrezzoUnitario><PrezzoTotale>{t}</PrezzoTotale>"
                 f"<AliquotaIVA>{a}</AliquotaIVA>{f'<Natura>{n}</Natura>' if n else ''}</DettaglioLinee>"
                 for i, (d, q, p, t, a, n) in enumerate(lines, 1))
    rs = "".join(f"<DatiRiepilogo><AliquotaIVA>{a}</AliquotaIVA>{f'<Natura>{n}</Natura>' if n else ''}"
                 f"<ImponibileImporto>{b}</ImponibileImporto><Imposta>{v}</Imposta>"
                 f"{'' if n else '<EsigibilitaIVA>I</EsigibilitaIVA>'}{f'<RiferimentoNormativo>{rn}</RiferimentoNormativo>' if rn else ''}"
                 f"</DatiRiepilogo>" for a, n, b, v, rn in riep)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<p:FatturaElettronica versione="FPR12" xmlns:p="http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2">
<FatturaElettronicaHeader><DatiTrasmissione><IdTrasmittente><IdPaese>IT</IdPaese><IdCodice>04765430634</IdCodice></IdTrasmittente>
<ProgressivoInvio>{prog}</ProgressivoInvio><FormatoTrasmissione>FPR12</FormatoTrasmissione><CodiceDestinatario>{cod}</CodiceDestinatario></DatiTrasmissione>
{SUP}
<CessionarioCommittente><DatiAnagrafici><IdFiscaleIVA><IdPaese>IT</IdPaese><IdCodice>{cust_piva}</IdCodice></IdFiscaleIVA>
<Anagrafica><Denominazione>{cust_name}</Denominazione></Anagrafica></DatiAnagrafici>
<Sede><Indirizzo>VIA MEDINA 5</Indirizzo><CAP>80133</CAP><Comune>NAPOLI</Comune><Provincia>NA</Provincia><Nazione>IT</Nazione></Sede></CessionarioCommittente>
</FatturaElettronicaHeader>
<FatturaElettronicaBody><DatiGenerali><DatiGeneraliDocumento><TipoDocumento>TD01</TipoDocumento><Divisa>EUR</Divisa>
<Data>{date}</Data><Numero>{num}</Numero><ImportoTotaleDocumento>{total}</ImportoTotaleDocumento></DatiGeneraliDocumento></DatiGenerali>
<DatiBeniServizi>{ls}{rs}</DatiBeniServizi>
<DatiPagamento><CondizioniPagamento>TP02</CondizioniPagamento><DettaglioPagamento><ModalitaPagamento>MP05</ModalitaPagamento>
<DataScadenzaPagamento>2025-04-30</DataScadenzaPagamento><ImportoPagamento>{total}</ImportoPagamento>
{'<IBAN>IT49S0306903496100000012345</IBAN>' if pay_iban else ''}</DettaglioPagamento></DatiPagamento>
</FatturaElettronicaBody></p:FatturaElettronica>
"""


x1 = fpa("00031", "02987651219", "HOTEL MEDINA S.R.L.", "M5UXCR1", "31/2025", "2025-03-20",
         [("Fornitura caffè in grani kg", "20.00", "18.50", "370.00", "22.00", None),
          ("Cornetti assortiti", "120.00", "0.90", "108.00", "10.00", None),
          ("Noleggio macchina espresso marzo", "1.00", "60.00", "60.00", "22.00", None)],
         [("22.00", None, "430.00", "94.60", None), ("10.00", None, "108.00", "10.80", None)], "643.40")
x2 = fpa("00032", "07345120633", "TIPOGRAFIA VESUVIO DI ESPOSITO GENNARO", "0000000", "32/2025", "2025-03-21",
         [("Catering inaugurazione", "1.00", "350.00", "350.00", "10.00", None)],
         [("10.00", None, "350.00", "35.00", None)], "385.00")
x3 = fpa("00033", "02987651219", "HOTEL MEDINA S.R.L.", "M5UXCR1", "33/2025", "2025-03-24",
         [("Fornitura caffè in grani kg", "8.00", "18.50", "148.00", "22.00", None),
          ("Zucchero bustine (conf. 1000)", "2.00", "16.00", "32.00", "22.00", None)],
         [("22.00", None, "200.00", "44.00", None)], "244.00")
x4 = fpa("00034", "02987651219", "HOTEL MEDINA S.R.L.", "M5UXCR1", "34/2025", "2025-03-25",
         [("Corso barista (formazione)", "1.00", "250.00", "250.00", "0.00", "N2"),
          ("Kit tazzine", "1.00", "40.00", "40.00", "22.00", None)],
         [("0.00", "N2", "250.00", "0.00", "Art. 7-ter DPR 633/72"), ("22.00", None, "40.00", "8.80", None)], "298.80")
open(f"{OUT}/IT04765430634_00031.xml", "w", encoding="utf-8").write(x1)
open(f"{OUT}/IT04765430634_00033.xml", "w", encoding="utf-8").write(x3)
open(f"{OUT}/IT04765430634_00034.xml", "w", encoding="utf-8").write(x4)
tmpx = f"{OUT}/.tmp32.xml"
open(tmpx, "w", encoding="utf-8").write(x2)
key = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".signer")
os.makedirs(key, exist_ok=True)
if not os.path.exists(f"{key}/c.pem"):
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", f"{key}/k.pem", "-out",
                    f"{key}/c.pem", "-days", "3650", "-subj", "/CN=Caffe Partenope Test Signer"], check=True,
                   capture_output=True)
subprocess.run(["openssl", "cms", "-sign", "-binary", "-nodetach", "-in", tmpx, "-signer", f"{key}/c.pem", "-inkey",
                f"{key}/k.pem", "-outform", "DER", "-out", f"{OUT}/IT04765430634_00032.xml.p7m"], check=True)
os.remove(tmpx)
expected["IT04765430634_00031.xml"] = {"sdi": "pass", "total": "643.40", "lines": 3}
expected["IT04765430634_00032.xml.p7m"] = {"sdi": "pass", "total": "385.00", "lines": 1}
expected["IT04765430634_00033.xml"] = {"sdi": "reject", "code": "00422",
                                       "why": "ImponibileImporto 200.00 but lines add up to 180.00"}
expected["IT04765430634_00034.xml"] = {"sdi": "reject", "code": "00445",
                                       "why": "generic Natura N2 without sub-code (N2.1 for art. 7-ter)"}
json.dump(expected, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected.json"), "w"),
          indent=2, ensure_ascii=False)
print(f"{len(expected)} documents written to {OUT}")
