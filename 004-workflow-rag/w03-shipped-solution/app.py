import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
CODEX = shutil.which("codex")
LOG_LOCK = threading.Lock()
REQ_LOG = HERE / "logs" / "requests.jsonl"
FB_LOG = HERE / "logs" / "feedback.jsonl"
KILL = HERE / CFG["kill_switch_file"]

PAGE = """<!doctype html>
<html lang="vi">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Trợ lý release notes</title>
<style>
body{font-family:system-ui,sans-serif;max-width:820px;margin:32px auto;padding:0 16px;color:#1f2937}
textarea{width:100%;min-height:180px;padding:10px;font:inherit;box-sizing:border-box}
button{padding:8px 14px;margin-top:8px;cursor:pointer}
pre{background:#f3f4f6;padding:14px;white-space:pre-wrap;border-radius:8px}
.row{display:flex;gap:8px;align-items:center;margin-top:12px}
input{padding:6px;flex:1}
</style></head>
<body>
<h1>Trợ lý release notes</h1>
<p>Dán danh sách thay đổi/commit, bấm tạo để nhận release notes có cấu trúc.</p>
<textarea id="changes" placeholder="Ví dụ: Thêm xuất CSV; Sửa lỗi crash khi thanh toán..."></textarea>
<button id="go">Tạo release notes</button>
<pre id="out">Chưa có kết quả.</pre>
<div class="row"><span>Góp ý:</span><button id="up">Hữu ích</button><button id="down">Chưa tốt</button></div>
<div class="row"><input id="comment" placeholder="Góp ý thêm (không bắt buộc)"><button id="send">Gửi góp ý</button></div>
<script>
let lastId = null;
async function generate(){
  const out = document.getElementById('out');
  out.textContent = 'Đang tạo...';
  const r = await fetch('/api/release-notes', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({changes: document.getElementById('changes').value})});
  const j = await r.json();
  lastId = j.request_id || null;
  if(!r.ok){ out.textContent = 'Lỗi: ' + (j.error || r.status); return; }
  const d = j.result;
  out.textContent = `${d.title}\\n\\n${d.summary}\\n\\nBreaking:\\n- ${d.breaking.join('\\n- ') || '(không có)'}\\n\\nFeatures:\\n- ${d.features.join('\\n- ') || '(không có)'}\\n\\nFixes:\\n- ${d.fixes.join('\\n- ') || '(không có)'}`;
}
async function feedback(rating){
  if(!lastId){ alert('Hãy tạo release notes trước.'); return; }
  await fetch('/api/feedback', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({request_id:lastId, rating, comment: document.getElementById('comment').value})});
  alert('Đã ghi nhận góp ý.');
}
document.getElementById('go').onclick = generate;
document.getElementById('up').onclick = () => feedback('up');
document.getElementById('down').onclick = () => feedback('down');
document.getElementById('send').onclick = () => feedback('comment');
</script>
</body></html>
"""


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def append_jsonl(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with LOG_LOCK:
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"ts": now(), **obj}, ensure_ascii=False) + "\n")


def call_model(changes):
    prompt = (HERE / f"prompt_{CFG['prompt_version']}.md").read_text(encoding="utf-8").replace("{changes}", changes)
    schema = HERE / "schemas" / "release_notes.schema.json"
    with tempfile.TemporaryDirectory() as tmp:
        out_file = Path(tmp) / "out.json"
        cmd = [
            CODEX, "exec", "-m", CFG["model"], "--effort", CFG["effort"], "-s", "read-only",
            "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
            "--json", "--output-schema", str(schema), "-C", str(HERE),
            "-o", str(out_file), "-",
        ]
        t0 = time.time()
        p = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, timeout=150)
        elapsed = int((time.time() - t0) * 1000)
        raw = out_file.read_text(encoding="utf-8", errors="replace").strip() if out_file.exists() else ""
    usage = {}
    for line in p.stdout.decode("utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("type") == "turn.completed":
            usage = ev.get("usage", {})
    meta = {
        "elapsed_ms": elapsed, "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
    }
    if p.returncode != 0 or not raw:
        raise RuntimeError(f"codex rc={p.returncode}: {p.stderr.decode('utf-8', 'replace')[-300:]}")
    return json.loads(raw), meta


def handle_release_notes(payload):
    request_id = uuid.uuid4().hex[:12]
    changes = str(payload.get("changes", "")).strip()
    base = {
        "request_id": request_id, "model": CFG["model"], "effort": CFG["effort"],
        "prompt_version": CFG["prompt_version"],
        "prompt_sha256": hashlib.sha256((HERE / f"prompt_{CFG['prompt_version']}.md").read_bytes()).hexdigest()[:12],
        "changes_chars": len(changes),
    }
    if not changes:
        append_jsonl(REQ_LOG, {**base, "ok": False, "status_code": 400, "error": "changes rỗng"})
        return 400, {"error": "changes rỗng", "request_id": request_id}
    if KILL.exists():
        append_jsonl(REQ_LOG, {**base, "ok": False, "status_code": 503, "error": "kill_switch_on"})
        return 503, {"error": "kill switch đang bật", "request_id": request_id}
    try:
        result, meta = call_model(changes)
    except Exception as exc:
        append_jsonl(REQ_LOG, {**base, "ok": False, "status_code": 502, "error": str(exc)[:300]})
        return 502, {"error": "model lỗi", "request_id": request_id}
    append_jsonl(REQ_LOG, {**base, **meta, "ok": True, "status_code": 200, "result_status": result.get("status"),
                           "breaking": len(result.get("breaking", [])), "features": len(result.get("features", [])), "fixes": len(result.get("fixes", []))})
    return 200, {"request_id": request_id, "result": result, "meta": meta}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/healthz":
            self.send_json(200, {
                "status": "ok" if not KILL.exists() else "kill_switch_on",
                "app": CFG["app"], "version": CFG["version"], "owner": CFG["owner"],
                "model": CFG["model"], "prompt_version": CFG["prompt_version"], "kill_switch": KILL.exists(),
            })
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length > 50000:
            self.send_json(413, {"error": "body quá lớn"})
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except Exception:
            self.send_json(400, {"error": "JSON không hợp lệ"})
            return
        if self.path == "/api/release-notes":
            code, obj = handle_release_notes(payload)
            self.send_json(code, obj)
        elif self.path == "/api/feedback":
            if not payload.get("request_id"):
                self.send_json(400, {"error": "thiếu request_id"})
                return
            append_jsonl(FB_LOG, {
                "request_id": payload.get("request_id"), "rating": payload.get("rating"),
                "comment": str(payload.get("comment", ""))[:500],
            })
            self.send_json(200, {"ok": True})
        else:
            self.send_json(404, {"error": "not found"})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8787")))
    args = ap.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"release-notes-assistant {CFG['version']} listening on http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()
