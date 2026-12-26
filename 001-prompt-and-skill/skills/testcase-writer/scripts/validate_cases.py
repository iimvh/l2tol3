# Kiem tra cases.json: dung schema, id lien tiep, phu du acceptance criteria.
# Dung: python scripts/validate_cases.py out/cases.json AC-1,AC-2,AC-3
import json
import re
import sys
from pathlib import Path

KEYS = {"id", "ac", "title", "type", "steps", "expected"}
TYPES = {"happy", "negative", "edge"}


def check(path, expected):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data.keys()) != {"cases"}:
        return ["file phai la object co dung mot khoa 'cases'"], 0
    cases = data["cases"]
    if not isinstance(cases, list) or not cases:
        return ["cases phai la mang khong rong"], 0

    errs = []
    covered = set()
    ids = []
    for i, c in enumerate(cases, 1):
        where = f"case #{i}"
        if not isinstance(c, dict):
            errs.append(f"{where}: phai la object")
            continue
        if set(c.keys()) != KEYS:
            thieu = KEYS - set(c.keys())
            thua = set(c.keys()) - KEYS
            errs.append(f"{where}: thieu truong {sorted(thieu) or '-'}, thua truong {sorted(thua) or '-'}")
            continue
        cid = c["id"]
        if not isinstance(cid, str) or not re.fullmatch(r"TC-[1-9][0-9]*", cid):
            errs.append(f"{where}: id phai co dang TC-1, TC-2, ...")
        else:
            ids.append(cid)
        ac = c["ac"]
        if not isinstance(ac, list) or not ac or any(not isinstance(x, str) or not re.fullmatch(r"AC-[1-9][0-9]*", x) for x in ac):
            errs.append(f"{where}: ac phai la mang khong rong gom AC-1, AC-2, ...")
        else:
            covered.update(ac)
        if not isinstance(c["title"], str) or not c["title"].strip():
            errs.append(f"{where}: title rong")
        if c["type"] not in TYPES:
            errs.append(f"{where}: type phai la happy, negative hoac edge")
        steps = c["steps"]
        if not isinstance(steps, list) or not steps or any(not isinstance(s, str) or not s.strip() for s in steps):
            errs.append(f"{where}: steps phai la mang khong rong cac buoc")
        if not isinstance(c["expected"], str) or not c["expected"].strip():
            errs.append(f"{where}: expected rong")

    if ids and ids != ["TC-%d" % i for i in range(1, len(ids) + 1)]:
        errs.append("id phai lien tiep TC-1..TC-%d, dang la %s" % (len(ids), ids))

    if expected:
        missing = sorted(expected - covered)
        extra = sorted(covered - expected)
        if missing:
            errs.append("thieu test case cho AC: %s" % ", ".join(missing))
        if extra:
            errs.append("case phu AC khong co trong requirement: %s" % ", ".join(extra))
    return errs, len(cases)


if len(sys.argv) < 2:
    print("dung: python validate_cases.py out/cases.json AC-1,AC-2")
    raise SystemExit(2)

expected = set()
if len(sys.argv) > 2:
    expected = {x.strip() for x in sys.argv[2].split(",") if x.strip()}

errs, n = check(sys.argv[1], expected)
if errs:
    print("FAIL %d loi" % len(errs))
    for e in errs:
        print("-", e)
    raise SystemExit(1)
print("OK %d case, phu %d/%d AC" % (n, len(expected), len(expected)))
