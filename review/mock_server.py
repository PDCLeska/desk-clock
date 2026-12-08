"""A stand-in for the clock's server on the desktop: serves pi/ and answers /config (the defaults from clockapp.py),
/wifi and the rest with harmless replies. Port 8781."""
import ast, json, os, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PI = sys.argv[1]
src = open(os.path.join(PI, "clockapp.py"), encoding="utf8").read()
tree = ast.parse(src)
DEFAULT = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") in ("DEFAULT", "DEFAULTS", "CFG0") for t in node.targets):
        DEFAULT = ast.literal_eval(node.value)
CFG = json.loads(json.dumps(DEFAULT))


def merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            merge(a[k], v)
        else:
            a[k] = v


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=PI, **k)

    def send_json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/config":
            return self.send_json({**CFG, "joined": None, "failed": None, "joining": None})
        if p in ("/wifi", "/wifi/scan"):
            return self.send_json({"ssid": "desktop", "nets": [], "hotspot": {"on": False}})
        if p in ("/setup", "/screen"):
            self.path = p + ".html"
        return super().do_GET()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        if self.path.startswith("/config"):
            try:
                merge(CFG, json.loads(body or b"{}"))
            except ValueError:
                pass
        return self.send_json({"ok": True})


ThreadingHTTPServer(("127.0.0.1", 8781), H).serve_forever()
