# kiem skill folder theo spec: frontmatter, name, description <= 1024 ky tu, ten thu muc khop name
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
skill_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / "skills" / "testcase-writer"
md = skill_dir / "SKILL.md"
errs = []
vals = {}

print("skill dir:", skill_dir.name)
if not md.is_file():
    errs.append("thieu SKILL.md")
    text = ""
else:
    text = md.read_text(encoding="utf-8")
if not text.startswith("---\n"):
    errs.append("frontmatter phai bat dau bang ---")
else:
    end = text.find("\n---\n", 4)
    if end < 0:
        errs.append("frontmatter khong dong bang ---")
        fm = ""
    else:
        fm = text[4:end]
    for key in ("name", "description"):
        m = re.search(rf"^{key}:[ \t]*(.*)$", fm, re.M)
        vals[key] = m.group(1).strip() if m else None
    if "metadata:" not in fm:
        errs.append("thieu metadata")

name = vals.get("name")
if not name:
    errs.append("thieu name")
else:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errs.append(f"name {name!r} khong phai chu thuong so va dau gach ngang")
    if len(name) > 64:
        errs.append(f"name dai {len(name)} ky tu, vuot 64")
    if name != skill_dir.name:
        errs.append(f"name {name!r} khac ten thu muc {skill_dir.name!r}")

desc = vals.get("description")
if not desc:
    errs.append("thieu description")
else:
    if len(desc) > 1024:
        errs.append(f"description dai {len(desc)} ky tu, vuot 1024")
    if not 20 <= len(desc):
        errs.append(f"description qua ngan ({len(desc)} ky tu)")

print("name:", repr(name), "folder khop:", name == skill_dir.name)
print("name regex [a-z0-9]+(-[a-z0-9]+)*:", bool(name and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)), "do dai:", len(name or ""))
print("description:", len(desc or ""), "ky tu (gioi han 1024), con lai:", 1024 - len(desc or ""))
for e in errs:
    print("FAIL:", e)
if errs:
    sys.exit(1)
print("PASS: SKILL.md dat spec")
