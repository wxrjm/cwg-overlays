"""CWG Podcast graphics editor.

    python podcast_server.py
    Editor:       http://127.0.0.1:8795/
    OBS sources:  http://127.0.0.1:8795/rundown.html  (and week-review, week-ahead, history, viewer-photo)
    Restream:     https://wxrjm.github.io/cwg-overlays/podcast/<same names>
                  (updated with the editor's "Send to Restream" button)

Standard library only. "Send to Restream" needs Git signed in to GitHub.
"""
import base64, json, os, shutil, subprocess, sys, threading, time, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8795
REPO = "https://github.com/wxrjm/cwg-overlays"
CLONE = os.path.join(HERE, "publish")
CONTENT = os.path.join(HERE, "content.json")
PHOTO = "photo.jpg"
lock = threading.Lock()


def git(*args, cwd=CLONE):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=180)
    except FileNotFoundError:
        raise RuntimeError("Git is not installed (git-scm.com)")
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:])
    return r.stdout


def publish():
    with lock:
        if not os.path.isdir(os.path.join(CLONE, ".git")):
            git("clone", "--depth", "1", REPO, CLONE, cwd=HERE)
        git("pull", "--ff-only")
        files = ["content.json"] + ([PHOTO] if os.path.exists(os.path.join(HERE, PHOTO)) else [])
        for name in files:
            shutil.copyfile(os.path.join(HERE, name), os.path.join(CLONE, "podcast", name))
        paths = ["podcast/" + n for n in files]
        git("add", *paths)
        if git("status", "--porcelain", "--", *paths).strip():
            git("commit", "-m", "Update podcast graphics", "--", *paths)
        git("push")


def updated(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get("updated", 0)
    except (OSError, ValueError):
        return 0


def sync():
    """Bring in edits made from a phone, so sending from this PC does not undo them."""
    with lock:
        if not os.path.isdir(os.path.join(CLONE, ".git")):
            git("clone", "--depth", "1", REPO, CLONE, cwd=HERE)
        git("pull", "--ff-only")
        remote = os.path.join(CLONE, "podcast")
        if updated(os.path.join(remote, "content.json")) > updated(CONTENT):
            for name in ("content.json", PHOTO):
                if os.path.exists(os.path.join(remote, name)):
                    shutil.copyfile(os.path.join(remote, name), os.path.join(HERE, name))


def write(path, data):
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def local(self):
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self.local():
            return self.send_error(403)
        if self.path == "/":
            self.path = "/editor.html"
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        # JSON-only + local Host: other websites in your browser cannot change what is on air
        if not self.local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(403, {"error": "Refused"})
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            if self.path == "/save":
                write(CONTENT, json.dumps(data, indent=2).encode())
            elif self.path == "/photo":
                write(os.path.join(HERE, PHOTO), base64.b64decode(data["jpeg"].split(",", 1)[1]))
            elif self.path == "/sync":
                sync()
            elif self.path == "/publish":
                publish()
            else:
                return self.reply(404, {"error": "Not found"})
            self.reply(200, {"ok": True, "stamp": int(time.time())})
        except Exception as e:
            self.reply(500, {"error": str(e)})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Podcast editor: http://127.0.0.1:{PORT}/   (Ctrl+C to stop)")
    threading.Timer(1, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}/")).start()
    server.serve_forever()
