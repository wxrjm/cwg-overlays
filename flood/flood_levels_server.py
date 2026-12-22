"""CWG "What Floods at This Level" server. Created by Ricky Matthews (@wxrjm)

    python flood_levels_server.py
    Dashboard:   http://127.0.0.1:8793/
    OBS source:  http://127.0.0.1:8793/obs     (1920 x 1080, never needs changing)

Click a gauge in the dashboard, press "Show on air", and the OBS source switches to it.
Standard library only.
"""
import json, os, re, sys, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8793
PAGE = os.path.join(HERE, "..", "cwg-flood-levels.html")
STATE = os.path.join(HERE, "on_air.json")


def current():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f).get("gauge", "")
    except (OSError, ValueError):
        return ""


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):   # refuse requests aimed at another host name (DNS rebinding)
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")

    def do_GET(self):
        path = self.path.split("?")[0]
        if not self.local():
            return self.send(403, b"{}")
        if path == "/current":
            return self.send(200, json.dumps({"gauge": current()}).encode())
        if path in ("/", "/obs"):
            with open(PAGE, "rb") as f:
                page = f.read()
            if path == "/obs":
                page = page.replace(b"const OBS=", b"const OBS=true||", 1)
            return self.send(200, page, "text/html")
        self.send(404, b"{}")

    def do_POST(self):
        # JSON only, so another website cannot switch what is on air
        if not self.local() or self.path != "/current" or self.headers.get("Content-Type") != "application/json":
            return self.send(403, b"{}")
        try:
            gauge = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 200)))["gauge"]
            if not re.fullmatch(r"[A-Z0-9]{3,8}", gauge):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send(400, b"{}")
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump({"gauge": gauge}, f)
        self.send(200, json.dumps({"gauge": gauge}).encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Dashboard:  http://127.0.0.1:{PORT}/\nOBS source: http://127.0.0.1:{PORT}/obs")
    webbrowser.open(f"http://127.0.0.1:{PORT}/")
    server.serve_forever()
