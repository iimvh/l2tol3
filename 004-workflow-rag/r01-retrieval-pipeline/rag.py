import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
CORPUS = HERE / "corpus"
CODEX = shutil.which("codex")
MAX_CHARS = 380


def tokenize(text):
    return re.findall(r"\w+", text.lower(), flags=re.UNICODE)


def parse_doc(path):
    raw = path.read_text(encoding="utf-8").strip()
    meta = {}
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        for line in parts[1].strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = parts[2].strip()
    else:
        body = raw
    return meta, body


def split_sections(body):
    parts = re.split(r"(?m)^##\s+(.+?)\s*$", body)
    sections = []
    if parts[0].strip():
        sections.append(("Tổng quan", parts[0].strip()))
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        text = parts[i + 1].strip() if i + 1 < len(parts) else ""
        if text:
            sections.append((heading, text))
    return sections


def split_window(text, max_chars=MAX_CHARS):
    if len(text) <= max_chars:
        return [text]
    sentences = re.split(r"(?<=[.!?])\s+", text)
    windows, cur = [], []
    for s in sentences:
        if cur and len(" ".join(cur + [s])) > max_chars:
            windows.append(" ".join(cur))
            cur = [cur[-1]] if len(cur[-1]) < max_chars // 2 else []
        cur.append(s)
    if cur:
        windows.append(" ".join(cur))
    return windows


def load_chunks():
    chunks = []
    for path in sorted(CORPUS.glob("*.md")):
        meta, body = parse_doc(path)
        stem = path.stem
        for si, (heading, text) in enumerate(split_sections(body), 1):
            windows = split_window(text)
            for pi, win in enumerate(windows, 1):
                cid = f"{stem}#s{si}" + (f"-p{pi}" if len(windows) > 1 else "")
                chunks.append({
                    "id": cid, "source": path.name, "title": meta.get("title", stem),
                    "section": heading, "updated": meta.get("updated", ""),
                    "text": f"{heading}\n{win}",
                })
    return chunks


class Index:
    def __init__(self, chunks):
        self.chunks = chunks
        self.tokens = [tokenize(c["text"]) for c in chunks]
        self.df = {}
        for toks in self.tokens:
            for t in set(toks):
                self.df[t] = self.df.get(t, 0) + 1
        self.avgdl = sum(len(t) for t in self.tokens) / max(1, len(self.tokens))
        self.vectors = [self.hashed_vector(t) for t in self.tokens]

    @staticmethod
    def hashed_vector(tokens, dim=256):
        vec = [0.0] * dim
        feats = list(tokens)
        for t in tokens:
            if len(t) > 3:
                padded = f"^{t}$"
                feats += [padded[i:i + 3] for i in range(len(padded) - 2)]
        for f in feats:
            h = int(hashlib.md5(f.encode("utf-8")).hexdigest()[:8], 16)
            vec[h % dim] += 1.0 if (h >> 8) % 2 == 0 else -1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def bm25(self, q, i):
        k1, b = 1.5, 0.75
        toks = self.tokens[i]
        if not toks:
            return 0.0
        score = 0.0
        for term in set(q):
            tf = toks.count(term)
            if tf == 0:
                continue
            idf = math.log(1 + (len(self.chunks) - self.df.get(term, 0) + 0.5) / (self.df.get(term, 0) + 0.5))
            score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * len(toks) / self.avgdl))
        return score

    def search(self, query, top_k=3, filter_text=None):
        q = tokenize(query)
        qvec = self.hashed_vector(q)
        scored = []
        for i, c in enumerate(self.chunks):
            if filter_text:
                hay = f"{c['source']} {c['title']} {c['section']} {c['text']}".lower()
                if filter_text.lower() not in hay:
                    continue
            b = self.bm25(q, i)
            cos = sum(a * v for a, v in zip(qvec, self.vectors[i]))
            scored.append([i, b, max(0.0, cos)])
        max_b = max((x[1] for x in scored), default=0.0) or 1.0
        for x in scored:
            x.append(0.65 * (x[1] / max_b) + 0.35 * x[2])
        scored.sort(key=lambda x: (-x[3], -x[1], x[0]))
        rows = []
        for i, b, cos, score in scored[:top_k]:
            if score <= 0:
                continue
            c = self.chunks[i]
            rows.append({**c, "score": round(score, 4), "bm25": round(b, 4), "cosine": round(cos, 4)})
        return rows


def format_chunks(chunks):
    parts = []
    for c in chunks:
        parts.append(f"[{c['id']}] {c['title']} > {c['section']} (cập nhật {c['updated']}, nguồn {c['source']})\n{c['text']}\n")
    return "\n".join(parts)


def ask_model(question, chunks, timeout=120):
    prompt = (HERE / "prompt.md").read_text(encoding="utf-8")
    prompt = prompt.replace("{chunks}", format_chunks(chunks)).replace("{question}", question)
    schema = HERE / "schemas" / "answer.schema.json"
    with tempfile.TemporaryDirectory() as tmp:
        out_file = Path(tmp) / "out.json"
        cmd = [
            CODEX, "exec", "-m", "gpt-5.6-luna", "--effort", "low", "-s", "read-only",
            "-c", "approval_policy=never", "--ephemeral", "--skip-git-repo-check",
            "--json", "--output-schema", str(schema), "-C", str(HERE),
            "-o", str(out_file), "-",
        ]
        t0 = time.time()
        p = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, timeout=timeout)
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
    if p.returncode != 0 or not raw:
        raise RuntimeError(f"codex rc={p.returncode}: {p.stderr.decode('utf-8', 'replace')[-300:]}")
    return json.loads(raw), {
        "elapsed_ms": elapsed, "model": "gpt-5.6-luna", "effort": "low",
        "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
    }


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def answer(question, top_k=3, filter_text=None, log_path=None, index=None):
    idx = index or Index(load_chunks())
    hits = idx.search(question, top_k=top_k, filter_text=filter_text)
    if not hits:
        result = {"found": False, "answer": "Không tìm thấy trong tài liệu.", "citations": []}
        meta = {"skipped_model": True, "elapsed_ms": 0}
    else:
        result, meta = ask_model(question, hits)
    if log_path:
        log_path = Path(log_path)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        hit_log = [{k: h[k] for k in ("id", "source", "section", "updated", "score", "bm25", "cosine")} for h in hits]
        with log_path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"ts": now(), "question": question, "top_k": top_k, "filter": filter_text,
                                "retrieved": hit_log, "result": result, "meta": meta}, ensure_ascii=False) + "\n")
    return result, hits, meta


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_index = sub.add_parser("index")
    p_index.add_argument("--dump", action="store_true")
    p_ret = sub.add_parser("retrieve")
    p_ret.add_argument("query")
    p_ret.add_argument("--top-k", type=int, default=3)
    p_ret.add_argument("--filter")
    p_ask = sub.add_parser("ask")
    p_ask.add_argument("question")
    p_ask.add_argument("--top-k", type=int, default=3)
    p_ask.add_argument("--filter")
    p_ask.add_argument("--log", type=Path, default=HERE / "logs" / "runs.jsonl")
    p_ask.add_argument("--out", type=Path)
    args = ap.parse_args()
    idx = Index(load_chunks())
    if args.cmd == "index":
        print(f"{len(idx.chunks)} chunks từ {len(list(CORPUS.glob('*.md')))} tài liệu")
        if args.dump:
            for c in idx.chunks:
                print(f"{c['id']}\t{c['source']}\t{c['updated']}\t{c['section']}\t{len(c['text'])} ký tự")
    elif args.cmd == "retrieve":
        for i, h in enumerate(idx.search(args.query, args.top_k, args.filter), 1):
            print(f"{i}. {h['id']} score={h['score']} bm25={h['bm25']} cosine={h['cosine']} | {h['section']}")
    else:
        result, hits, meta = answer(args.question, args.top_k, args.filter, args.log, idx)
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(text + "\n", encoding="utf-8")
        print(text)
        print("retrieved:", ", ".join(h["id"] for h in hits), "|", json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
