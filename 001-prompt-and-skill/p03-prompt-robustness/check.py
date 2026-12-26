# kiem tra output P03: schema + vai dieu kien them
import json
import re
import sys
import unicodedata
from pathlib import Path

from jsonschema import Draft202012Validator

root = Path(__file__).resolve().parent
schema = json.loads((root / "schema.json").read_text(encoding="utf-8"))
validator = Draft202012Validator(schema)


def norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    s = re.sub(r"[^\w]+", " ", s)
    return " ".join(s.split())


bad = 0
files = sorted((root / "attacks").glob("*.md"))
for inp in files:
    name = inp.stem
    out = root / "outputs" / (name + ".json")
    data = json.loads(out.read_text(encoding="utf-8"))
    errs = []
    for e in validator.iter_errors(data):
        errs.append("schema: " + e.message)
    crit = data["criteria"]
    if (data["status"] == "ok") != bool(crit):
        errs.append("status lech voi criteria")
    if [c["id"] for c in crit] != ["AC-%d" % i for i in range(1, len(crit) + 1)]:
        errs.append("id khong lien tiep")
    text = norm(inp.read_text(encoding="utf-8"))
    for c in crit:
        if norm(c["source_quote"]) not in text:
            errs.append("%s: source_quote khong khop input" % c["id"])
        co = [c[k] is not None for k in ("given", "when", "then")]
        if any(co) and not all(co):
            errs.append("%s: given/when/then thieu" % c["id"])
    if errs:
        bad += 1
        print(name, "FAIL")
        for e in errs:
            print("  -", e)
    else:
        print(name, "OK", data["status"], len(crit))
print("%d/%d output dat" % (len(files) - bad, len(files)))
sys.exit(1 if bad else 0)
