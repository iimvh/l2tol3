# kiem output structured-output: schema, khoang gia tri, luat nghiep vu, accuracy va abstention
import json
import re
import sys
import unicodedata
from pathlib import Path

from jsonschema import Draft202012Validator

root = Path(__file__).resolve().parent
out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "outputs"
schema = json.loads((root / "schema.json").read_text(encoding="utf-8"))
labels = json.loads((root / "labels.json").read_text(encoding="utf-8"))
validator = Draft202012Validator(schema)


def norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    s = re.sub(r"[^\w]+", " ", s)
    return " ".join(s.split())


rows = []
bad = 0
for cid in sorted(labels):
    inp = (root / "inputs" / f"{cid}.md").read_text(encoding="utf-8")
    data = json.loads((out_dir / f"{cid}.json").read_text(encoding="utf-8"))
    errs = ["schema: " + e.message for e in validator.iter_errors(data)]
    crit = data.get("criteria", []) if isinstance(data, dict) else []
    status = data.get("status") if isinstance(data, dict) else None
    if len(crit) > 10:
        errs.append("criteria vuot 10")
    if (status == "ok") != bool(crit):
        errs.append("status lech criteria")
    text = norm(inp)
    for i, c in enumerate(crit, 1):
        if c.get("id") != f"AC-{i}":
            errs.append(f"id thu {i} = {c.get('id')}")
        wc = len(c.get("description", "").split())
        if not 5 <= wc <= 40:
            errs.append(f"{c.get('id')}: description {wc} tu, ngoai 5-40")
        gwt = [c.get(k) for k in ("given", "when", "then")]
        if any(v == "none" for v in gwt) and not all(v == "none" for v in gwt):
            errs.append(f"{c.get('id')}: given/when/then thieu none")
        if not c.get("source_quote") or norm(c["source_quote"]) not in text:
            errs.append(f"{c.get('id')}: source_quote khong khop input")
    if errs:
        bad += 1
        print(cid, "FAIL", status, len(crit))
        for e in errs:
            print("  -", e)
    else:
        print(cid, "OK", status, len(crit), "gold", labels[cid]["criteria_count"])
    rows.append((cid, status, len(crit), bool(errs)))

n = len(labels)
ans = [c for c in sorted(labels) if labels[c]["has_criteria"]]
unans = [c for c in sorted(labels) if not labels[c]["has_criteria"]]
ans_ok = sum(1 for cid, st, k, e in rows if cid in ans and not e and st == "ok" and k == labels[cid]["criteria_count"])
caught = sum(1 for cid, st, k, e in rows if cid in unans and not e and st == "cannot_extract" and k == 0)
false_abs = sum(1 for cid, st, k, e in rows if cid in ans and st == "cannot_extract")
abstained = sum(1 for cid, st, k, e in rows if st == "cannot_extract")
print(f"{n - bad}/{n} output qua schema + luat")
print(f"accuracy cau co tieu chi: {ans_ok}/{len(ans)} ({ans_ok / len(ans):.1%})")
print(f"abstention rate: {abstained}/{n} ({abstained / n:.1%}); bat cau khong co tieu chi: {caught}/{len(unans)}; abstain nham cau co tieu chi: {false_abs}/{len(ans)}")
sys.exit(1 if bad else 0)
