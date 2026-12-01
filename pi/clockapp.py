#!/usr/bin/env python3
"""The desk clock's page server on the Pi (forked from the wave machine's waveapp.py, motors removed).

Serves the round screen's page, the phone setup page and the shared settings on http://<pi>:8080.
  /screen          the round page (kiosk.sh shows it full screen)
  /setup           the phone page (the clock's Setup page shows its QR)
  /config          GET: all settings (JSON); POST: a part of them, merged and saved (config.json)
  /backlight       POST ?mode=day|night: the screen at that mode's brightness; ?pct=N: a preview
  /wifi            GET: network, state, address;  /wifi/scan: networks seen;  POST /wifi {ssid, password}: join
  /state           a small JSON heartbeat: kiosk.sh waits for it at boot
Both the round page and the phone use the same config.json, so a change on one shows on the other.
Wi-Fi passwords are never in config.json: NetworkManager keeps them.
Run:  python3 clockapp.py   (started at boot by crontab @reboot: install.sh)
"""
import copy
import glob
import json
import os
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", 8080))   # 8080 on the Pi; PORT=... to test elsewhere
HERE = os.path.dirname(os.path.abspath(__file__))
CONF = os.path.join(HERE, "config.json")
FILES = {"/screen": ("screen.html", "text/html; charset=utf-8"),
         "/setup": ("setup.html", "text/html; charset=utf-8"),
         "/fonts/inter-latin-wght-normal.woff2": ("fonts/inter-latin-wght-normal.woff2", "font/woff2")}
START = time.time()

DEFAULT = {
    "wifi": {"autoReconnect": True},
    "display": {"brightness": 75},                       # %, 5..100
    "nightMode": {"automatic": False, "startTime": "22:00", "endTime": "07:00", "brightness": 10},   # 1..30
    "clock": {"home": "Cary, NC"},                       # the time zone is the Pi's own
    "marine": {"default": "herzliya", "locations": [
        {"id": "herzliya", "n": "Herzliya Marina", "lat": 32.16, "lon": 34.79},
        {"id": "hatteras", "n": "Cape Hatteras", "lat": 35.22, "lon": -75.53},
        {"id": "wrightsville", "n": "Wrightsville Beach", "lat": 34.21, "lon": -77.79},
        {"id": "nazare", "n": "Nazaré", "lat": 39.60, "lon": -9.08},
        {"id": "hossegor", "n": "Hossegor", "lat": 43.66, "lon": -1.45},
        {"id": "oahu", "n": "North Shore, Oahu", "lat": 21.66, "lon": -158.05},
        {"id": "jbay", "n": "Jeffreys Bay", "lat": -34.05, "lon": 24.93},
        {"id": "bells", "n": "Bells Beach", "lat": -38.37, "lon": 144.28}]},
    "setup": {"configured": False},
}
LOCK = threading.Lock()


def merge(a, b):
    """b into a: dicts merged key by key, anything else (lists too) replaced."""
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            merge(a[k], v)
        else:
            a[k] = v
    return a


def load():
    c = copy.deepcopy(DEFAULT)
    try:
        with open(CONF) as f:
            merge(c, json.load(f))
    except (OSError, ValueError):
        pass
    return c


CFG = load()
MODE = {"m": "day"}


def save():
    tmp = CONF + ".tmp"
    with open(tmp, "w") as f:
        json.dump(CFG, f, indent=1, ensure_ascii=False)
    os.replace(tmp, CONF)


def clamp(v, lo, hi):
    return max(lo, min(hi, int(v)))


def tidy():
    CFG["display"]["brightness"] = clamp(CFG["display"]["brightness"], 5, 100)
    CFG["nightMode"]["brightness"] = clamp(CFG["nightMode"]["brightness"], 1, 30)


# ---- the backlight (the DSI screen's: /sys/class/backlight/*, group video, no sudo) ----
def backlight(pct):
    for d in glob.glob("/sys/class/backlight/*"):
        try:
            mx = int(open(os.path.join(d, "max_brightness")).read())
            with open(os.path.join(d, "brightness"), "w") as f:
                f.write(str(max(1, round(mx * pct / 100))))
        except (OSError, ValueError):
            pass


def apply_mode():
    backlight(CFG["nightMode"]["brightness"] if MODE["m"] == "night" else CFG["display"]["brightness"])


# ---- Wi-Fi (NetworkManager) ----
def nm(*args, timeout=8):
    try:
        r = subprocess.run(["nmcli", *args], capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def split_t(line):
    """nmcli -t fields: ':' separated, '\\:' inside a field."""
    out, cur, esc = [], "", False
    for ch in line:
        if esc:
            cur += ch
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == ":":
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def wifi_state():
    st = {"ssid": None, "state": "disconnected", "ip": None, "signal": None}
    _, out = nm("-t", "-f", "DEVICE,TYPE,STATE", "dev")
    for line in out.splitlines():
        f = split_t(line)
        if len(f) >= 3 and f[1] == "wifi":
            s = f[2]
            st["state"] = "connected" if s == "connected" else "connecting" if "connecting" in s else "disconnected"
            _, info = nm("-t", "-f", "IP4.ADDRESS", "dev", "show", f[0])
            for l in info.splitlines():
                if l.startswith("IP4.ADDRESS"):
                    st["ip"] = l.split(":", 1)[1].split("/")[0]
                    break
    _, out = nm("-t", "-f", "ACTIVE,SSID,SIGNAL", "dev", "wifi")
    for line in out.splitlines():
        f = split_t(line)
        if len(f) >= 3 and f[0] == "yes":
            st["ssid"], st["signal"] = f[1], int(f[2] or 0)
    return st


def wifi_scan():
    _, out = nm("-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list")
    seen = {}
    for line in out.splitlines():
        f = split_t(line)
        if len(f) >= 3 and f[0] and (f[0] not in seen or int(f[1] or 0) > seen[f[0]]["signal"]):
            seen[f[0]] = {"ssid": f[0], "signal": int(f[1] or 0), "secure": bool(f[2] and f[2] != "--")}
    return sorted(seen.values(), key=lambda n: -n["signal"])


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind="application/json", code=200):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return {}

    def query(self):
        q = {}
        if "?" in self.path:
            for kv in self.path.split("?", 1)[1].split("&"):
                k, _, v = kv.partition("=")
                q[k] = v
        return q

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in FILES:
            name, kind = FILES[path]
            try:
                with open(os.path.join(HERE, name), "rb") as f:
                    self.reply(f.read(), kind)
            except OSError:
                self.send_error(404)
        elif path == "/config":
            with LOCK:
                self.reply(CFG)
        elif path == "/wifi":
            self.reply(wifi_state())
        elif path == "/wifi/scan":
            self.reply(wifi_scan())
        elif path == "/state":
            self.reply({"ok": True, "up": round(time.time() - START)})
        elif path == "/":
            self.send_response(302)
            self.send_header("Location", "/screen")
            self.end_headers()
        else:
            self.send_error(404)

    def do_POST(self):
        path = self.path.split("?")[0]
        if path == "/config":
            with LOCK:
                merge(CFG, self.body())
                tidy()
                save()
                apply_mode()
                self.reply(CFG)
        elif path == "/backlight":
            q = self.query()
            if q.get("mode") in ("day", "night"):
                MODE["m"] = q["mode"]
                apply_mode()
            elif "pct" in q:
                backlight(clamp(float(q["pct"]), 1, 100))
            self.reply({"ok": True, "mode": MODE["m"]})
        elif path == "/wifi":
            b = self.body()
            ssid, pw = str(b.get("ssid", "")), str(b.get("password", ""))
            if not ssid:
                return self.reply({"ok": False, "msg": "no network name"}, code=400)
            args = ["dev", "wifi", "connect", ssid] + (["password", pw] if pw else [])
            rc, out = nm(*args, timeout=40)
            if rc == 0:
                with LOCK:
                    CFG["setup"]["configured"] = True
                    save()
            self.reply({"ok": rc == 0, "msg": out.strip()[-300:]})
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    apply_mode()
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"desk clock page on :{PORT}", flush=True)
    srv.serve_forever()
