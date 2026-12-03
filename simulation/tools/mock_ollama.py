"""
simulation/tools/mock_ollama.py
-------------------------------
A tiny stand-in for the Ollama API (/api/tags, /api/generate, /api/chat)
for machines that cannot download a model (offline CI, a laptop without
enough RAM). It understands the usual transport requests with simple rules
and answers in the same JSON shape the reasoning agent asks Llama for.

It is NOT a language model. Use it only to test the plumbing:
    docker compose --profile mock-llm up      (and set LLM_HOST=mock-llm in .env)
"""

import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ALIASES = {
    "manufacturing_1": ["manufacturing 1", "manufacturing_1", "manufacturing", "cell 1", "mfg"],
    "quality_station": ["quality", "qc", "inspection", "conveyor"],
    "package_area": ["packag", "pack"],
    "waste_area": ["waste", "reject", "scrap", "bin"],
    "rest_position": ["rest", "park", "charg"],
}


def understand(text: str) -> dict:
    t = text.lower()
    m = re.search(r"\b(?:take|move|bring|carry|get|transport)\s+(?:the\s+|a\s+|\d+\s+)?([A-Za-z0-9_-]+)", text, re.I)
    if not m:
        return {"error": "not a transport job"}
    product = m.group(1)

    def find(after_words, default):
        for w in after_words:
            i = t.find(w)
            if i >= 0:
                tail = t[i:]
                for loc, keys in ALIASES.items():
                    if any(k in tail[:60] for k in keys):
                        return loc
        return default

    source = find(["from "], None)
    if source is None:
        return {"error": "no source location"}
    return {"product": product, "source": source, "quality_check": "quality_station",
            "success_dest": find(["good", "pass", "ok parts"], "package_area"),
            "fail_dest": find(["bad", "fail", "reject", "ng"], "waste_area")}


class H(BaseHTTPRequestHandler):
    model = "llama3:8b"

    def log_message(self, *a):
        pass

    def _send(self, body):
        raw = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/api/tags"):
            return self._send({"models": [{"name": self.model, "model": self.model}]})
        self._send({"status": "mock ollama"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path.startswith("/api/generate"):
            return self._send({"model": body.get("model"), "done": True,
                               "response": json.dumps(understand(body.get("prompt", "")))})
        if self.path.startswith("/api/chat"):
            user = next((m["content"] for m in reversed(body.get("messages", [])) if m.get("role") == "user"), "")
            return self._send({"model": body.get("model"), "done": True,
                               "message": {"role": "assistant", "content": json.dumps(understand(user))}})
        self.send_response(404)
        self.end_headers()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=11434)
    p.add_argument("--model", default="llama3:8b")
    a = p.parse_args()
    H.model = a.model
    print(f"mock Ollama on :{a.port} pretending to be {a.model}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
