# Render cases.json thanh bang Markdown co dinh.
# Dung: python scripts/render_cases.py out/cases.json out/cases.md
import json
import sys
from pathlib import Path

if len(sys.argv) != 3:
    print("dung: python scripts/render_cases.py out/cases.json out/cases.md")
    raise SystemExit(2)

out = Path(sys.argv[2])
if out.as_posix() != "out/cases.md":
    print("chi ghi duoc out/cases.md")
    raise SystemExit(2)


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
lines = [
    "| ID | AC | Loai | Tieu de | Cac buoc | Ket qua mong doi |",
    "|---|---|---|---|---|---|",
]
for c in data["cases"]:
    steps = "<br>".join(f"{i}. {cell(s)}" for i, s in enumerate(c["steps"], 1))
    lines.append(
        f"| {c['id']} | {', '.join(c['ac'])} | {c['type']} | {cell(c['title'])} | {steps} | {cell(c['expected'])} |"
    )
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("da ghi", out, len(data["cases"]), "case")
