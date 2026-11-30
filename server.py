"""Study hub helper: a tiny local server so the hub's AI panel can talk to the Qwen model.
Needs only Python 3 (nothing to pip install). start_hub.bat launches it."""
import json
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8002
LLAMA = "http://127.0.0.1:8081"     # llama-server running Qwen
ALLOWED = ("null", f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}")   # "null" = hub opened as a file
SYSTEM = ("You are a patient study assistant inside a revision hub for an Indian S.Y.B.Com Semester 3 student. "
          "Subjects: Principles of Management, Income Tax, Micro Economics for Business, Corporate Accounting, HRM, "
          "Practical Accounting and Reporting (GST), Indian Knowledge System. Explain simply, in short structured points, "
          "exam-oriented. If you are not sure about a figure, rate, section number or definition, say so and tell the "
          "student to check the textbook or notes. Never invent facts. Keep answers under about 200 words unless asked for more.")


def qwen_up():
    try:
        urllib.request.urlopen(LLAMA + "/health", timeout=0.5).close()
        return True
    except Exception:
        return False


def llama_chat(msgs, max_tokens=500):
    """Stream a reply from llama-server. Yields nothing if it is down."""
    body = {"messages": msgs, "stream": True, "max_tokens": max_tokens, "temperature": 0.6,
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(LLAMA + "/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    try:
        resp = urllib.request.urlopen(req, timeout=300)
    except urllib.error.URLError:
        return
    with resp:
        for raw in resp:
            line = raw.decode("utf-8").strip()
            if line.startswith("data:") and not line.endswith("[DONE]"):
                text = json.loads(line[5:])["choices"][0].get("delta", {}).get("content") or ""
                if text:
                    yield text


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _cors(self):
        origin = self.headers.get("Origin")
        if origin in ALLOWED:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

    def _json(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self._cors()
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        if self.path.split("?")[0] == "/api/ping":
            return self._json(200, {"ok": True, "qwen": qwen_up()})
        self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path.split("?")[0] != "/api/ask":
            return self._json(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(n)) if 0 < n <= 20000 else {}
        except ValueError:
            body = {}
        text = str(body.get("text", "")).strip()[:1500]
        if not text:
            return self._json(400, {"error": "empty question"})
        context = str(body.get("context", "")).strip()[:1800]
        history = [{"role": m["role"], "content": m["content"][:1500]} for m in (body.get("history") or [])[-4:]
                   if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)]
        system = SYSTEM + (f'\n\nThe student is looking at this part of the hub right now:\n"""\n{context}\n"""' if context else "")
        msgs = [{"role": "system", "content": system}] + history + [{"role": "user", "content": text}]

        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.send_header("Cache-Control", "no-store")
        self._cors()
        self.end_headers()

        def emit(obj):
            self.wfile.write((json.dumps(obj) + "\n").encode())
            self.wfile.flush()

        try:
            got = False
            for piece in llama_chat(msgs):
                got = True
                emit({"type": "token", "text": piece})
            emit({"type": "done"} if got else {"type": "notice", "text": "The AI model isn't running. Double-click start_hub.bat."})
        except OSError:      # the browser closed the panel or pressed Stop
            pass


if __name__ == "__main__":
    print(f"Study hub helper running on http://127.0.0.1:{PORT}  (close this window to stop)")
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
