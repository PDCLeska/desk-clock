#!/usr/bin/env python3
"""The desk clock's page server on the Pi (forked from the wave machine's waveapp.py, motors removed).

Serves the round screen's page and its font on http://localhost:8080; kiosk.sh shows it full screen.
  /screen  the page (sea + clock, Open-Meteo forecast fetched by the page itself, no key)
  /state   a small JSON heartbeat: kiosk.sh waits for it at boot
Run:  python3 clockapp.py   (started at boot by crontab @reboot: install.sh)
"""
import json
import os
import signal
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", 8080))   # 8080 on the Pi; PORT=... to test elsewhere
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {"/screen": ("screen.html", "text/html; charset=utf-8"),
         "/fonts/inter-latin-wght-normal.woff2": ("fonts/inter-latin-wght-normal.woff2", "font/woff2")}
START = time.time()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in FILES:
            name, kind = FILES[path]
            try:
                with open(os.path.join(HERE, name), "rb") as f:
                    body = f.read()
            except OSError:
                self.send_error(404)
                return
        elif path == "/state":
            body, kind = json.dumps({"ok": True, "up": round(time.time() - START)}).encode(), "application/json"
        elif path == "/":
            self.send_response(302)
            self.send_header("Location", "/screen")
            self.end_headers()
            return
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"desk clock page on :{PORT}", flush=True)
    srv.serve_forever()
