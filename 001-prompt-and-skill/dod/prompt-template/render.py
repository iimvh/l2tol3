# render prompt cố định: thiếu biến thì dừng, escape giá trị người dùng, log template id/version/hash
import hashlib
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGS = HERE / "calls.jsonl"
PLACEHOLDER = re.compile(r"\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def log(entry):
    with LOGS.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def die(base, reason):
    log({**base, "event": "error", "reason": reason})
    sys.exit(reason)


if len(sys.argv) != 5:
    sys.exit("dùng: python render.py <template_file> <vars.json> <out.md> <call_id>")
tpl_path, vars_path, out_path, call_id = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
stem = tpl_path.name[:-3] if tpl_path.name.endswith(".md") else tpl_path.name
if ".v" not in stem:
    sys.exit("tên template phải dạng <id>.v<version>.md")
tpl_id, version = stem.rsplit(".v", 1)
tpl = tpl_path.read_text(encoding="utf-8")
base = {
    "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
    "call_id": call_id,
    "template_id": tpl_id,
    "version": version,
    "template_sha256": sha(tpl),
}
needed = sorted(set(PLACEHOLDER.findall(tpl)))
if not needed:
    die(base, "template không có biến nào")
try:
    values = json.loads(vars_path.read_text(encoding="utf-8"))
except Exception as e:
    die(base, f"vars.json lỗi: {e}")
if not isinstance(values, dict):
    die(base, "vars phải là JSON object")
missing = [name for name in needed if name not in values]
if missing:
    die(base, "thiếu biến: " + ", ".join(missing))
for name in needed:
    val = values[name]
    if not isinstance(val, str) or not val.strip():
        die(base, f"biến {name} phải là chuỗi khác rỗng")
    if len(val) > 4000:
        die(base, f"biến {name} dài {len(val)} ký tự, vượt 4000")


def escape(val):
    val = html.escape(val, quote=True)
    return val.replace("{", "&#123;").replace("}", "&#125;")


rendered = PLACEHOLDER.sub(lambda m: escape(values[m.group(1)]), tpl)
if PLACEHOLDER.search(rendered):
    die(base, "còn placeholder sau khi render")
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(rendered, encoding="utf-8", newline="\n")
log({**base, "event": "rendered", "vars": needed, "rendered_sha256": sha(rendered), "out": out_path.name})
print(call_id, f"{tpl_id} v{version}", "sha256", base["template_sha256"][:16], "->", out_path)
