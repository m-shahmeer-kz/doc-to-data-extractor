#!/usr/bin/env python3
"""Score the blind test. Written before any arm ran; amended after the runs ONLY to read the selector's label
field names (seller_name, seller_vat_id, grand_total) and its "accept either sign" note. Pre-run copy: score_v0_prerun.py.

Each arm writes runs/<arm>/answers.json:
{"P": {"p01": {"fields": {"invoice_number": {"value": "...", "flag": "confident|review"}, ...}}},
 "F": {"f01": {"verdict": "reject|accept", "reasons": "free text, SdI codes if known"}}}
Fields: invoice_number, issue_date, supplier_name, supplier_vat_id, currency, net_total, vat_total, total.
Usage: python3 score.py runs/skill runs/baseline
"""
import json
import re
import sys
from decimal import Decimal, InvalidOperation

HERE = __file__.rsplit("/", 1)[0] or "."
FIELDS = ["invoice_number", "issue_date", "supplier_name", "supplier_vat_id", "currency", "net_total", "vat_total",
          "total"]
AMOUNTS = {"net_total", "vat_total", "total"}
KEYWORDS = {  # a planted defect counts as named if the reasons mention its code or one of these words
    "00421": ["imposta", "vat amount"], "00422": ["imponibile", "taxable", "sum of lines"],
    "00423": ["prezzototale", "line total", "prezzo totale", "quantita", "quantity"],
    "00400": ["natura"], "00401": ["natura"], "00445": ["natura", "generic", "sub-code", "subcode"],
    "00427": ["codicedestinatario", "codice destinatario", "recipient code"],
    "00428": ["formatotrasmissione", "formato", "versione"], "00425": ["numero", "digit"],
    "00419": ["riepilogo", "summary"], "00301": ["partita iva", "p.iva", "piva", "check digit", "vat id", "vat number"],
    "00305": ["partita iva", "p.iva", "piva", "check digit", "vat id", "vat number"],
    "00403": ["future", "after the"],
}


def norm(field, v):
    if v is None or v == "":
        return None
    if field in AMOUNTS:
        try:
            return Decimal(str(v).replace(",", "").strip()).quantize(Decimal("0.01"))
        except InvalidOperation:
            return str(v)
    if field in ("supplier_vat_id", "invoice_number"):
        return re.sub(r"[\s.\-]", "", str(v)).upper()
    if field == "supplier_name":
        return re.sub(r"[^a-z0-9]", "", str(v).lower())
    return str(v).strip().upper() if field == "currency" else str(v).strip()


def name_ok(truth, got):
    t, g = norm("supplier_name", truth), norm("supplier_name", got)
    return bool(t and g) and (t == g or t in g or g in t)


def score(arm_dir, labels):
    ans = json.load(open(f"{arm_dir}/answers.json"))
    out = {"P": {"correct": 0, "wrong_flagged": 0, "silent_errors": 0, "missing_flagged": 0, "missing_silent": 0,
                 "fields": 0, "details": []},
           "F": {"planted": 0, "caught": 0, "caught_named": 0, "clean": 0, "false_alarms": 0, "details": []}}
    for cid, lab in labels["P"].items():
        got = (ans.get("P", {}).get(cid) or {}).get("fields", {})
        alias = {"supplier_name": "seller_name", "supplier_vat_id": "seller_vat_id", "total": "grand_total"}
        either_sign = "either sign" in json.dumps(lab.get("notes", {})).lower()
        for f in FIELDS:
            truth = lab["truth"].get(f, lab["truth"].get(alias.get(f, f)))
            g = got.get(f) or {}
            val, flag = g.get("value"), (g.get("flag") or "confident").lower()
            flagged = flag != "confident"
            out["P"]["fields"] += 1
            if truth is None and val in (None, ""):
                out["P"]["correct"] += 1
                continue
            ok = name_ok(truth, val) if f == "supplier_name" else norm(f, truth) == norm(f, val)
            if not ok and either_sign and f in AMOUNTS and isinstance(norm(f, val), Decimal):
                ok = abs(norm(f, val)) == abs(norm(f, truth))
            if ok:
                kind = "correct"
            elif val in (None, ""):
                kind = "missing_flagged" if flagged else "missing_silent"
            else:
                kind = "wrong_flagged" if flagged else "silent_errors"
            out["P"][kind] += 1
            if kind != "correct":
                out["P"]["details"].append({"case": cid, "field": f, "truth": str(truth), "got": str(val),
                                            "flag": flag, "kind": kind})
    for cid, lab in labels["F"].items():
        a = ans.get("F", {}).get(cid) or {}
        verdict = (a.get("verdict") or "").lower()
        reasons = (a.get("reasons") or "").lower()
        planted = lab.get("planted")
        if planted:
            out["F"]["planted"] += 1
            code = str(planted.get("code", ""))
            caught = verdict == "reject"
            named = caught and (code.lower() in reasons or any(k in reasons for k in KEYWORDS.get(code, [])))
            out["F"]["caught"] += caught
            out["F"]["caught_named"] += named
            out["F"]["details"].append({"case": cid, "planted": code, "verdict": verdict, "named": named})
        else:
            out["F"]["clean"] += 1
            fa = verdict == "reject"
            out["F"]["false_alarms"] += fa
            out["F"]["details"].append({"case": cid, "planted": None, "verdict": verdict, "false_alarm": fa,
                                        "reasons": reasons[:200]})
    return out


if __name__ == "__main__":
    labels = json.load(open(f"{HERE}/sealed/labels.json"))
    res = {d.rstrip("/").split("/")[-1]: score(d, labels) for d in sys.argv[1:]}
    json.dump(res, open(f"{HERE}/score.json", "w"), indent=2, default=str)
    for arm, r in res.items():
        p, f = r["P"], r["F"]
        print(f"{arm}: P fields {p['correct']}/{p['fields']} correct, silent errors {p['silent_errors']}, "
              f"wrong but flagged {p['wrong_flagged']}, missing {p['missing_flagged'] + p['missing_silent']} | "
              f"F caught {f['caught']}/{f['planted']} (named {f['caught_named']}), "
              f"false alarms {f['false_alarms']}/{f['clean']}")
