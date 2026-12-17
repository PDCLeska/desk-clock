#!/usr/bin/env python3
"""The desk clock's page server on the Pi (forked from the wave machine's waveapp.py, motors removed).

Serves the round screen's page, the phone setup page and the shared settings on http://<pi>:8080.
  /screen          the round page (kiosk.sh shows it full screen)
  /setup           the phone page (the clock's Setup page shows its QR)
  /config          GET: all settings (JSON); POST: a part of them, merged and saved (config.json)
  /backlight       POST ?mode=day|night: the screen at that mode's brightness; ?off=1: off (night power button); ?pct=N: a preview
  /wifi            GET: network, state, address;  /wifi/scan: networks seen;  POST /wifi {ssid, password}: join
  /hotspot         POST ?on=1[&min=5]: the "Sea Clock" setup hotspot (10.42.0.1);  ?on=0: off, back on the Wi-Fi
  /lights         GET: the lights page (WiZ bulbs, or demo ones while none are saved: lights.py)
  /lights/find     GET: WiZ bulbs on the network;  POST /lights/set {id, on | dim}, /lights/alloff, /lights/blink {ip}
  Place: config clock {home, auto, tz}: automatic by the network's public address, or picked on the phone; the tz
                   goes to Chromium through the file ./tz (kiosk.sh)
  /update          GET: installed / newest on GitHub / last update (?check: look now); POST: install now (update.py)
  /state           a small JSON heartbeat: kiosk.sh waits for it at boot
Both the round page and the phone use the same config.json, so a change on one shows on the other.
Wi-Fi passwords are never in config.json: NetworkManager keeps them.
Run:  python3 clockapp.py   (started at boot by crontab @reboot: install.sh)
"""
import copy
import glob
import html
import json
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import lights
import update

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
    "clock": {"home": "Cary, NC", "auto": True, "tz": ""},   # auto: place and time zone by the network (IP)
    "marine": {"default": "herzliya", "locations": [
        {"id": "herzliya", "n": "Herzliya Marina", "lat": 32.16, "lon": 34.79},
        {"id": "meganisi", "n": "Meganisi", "lat": 38.62, "lon": 20.80},     # Amir's places (2026-12-07)
        {"id": "fiskardo", "n": "Fiskardo", "lat": 38.47, "lon": 20.60},
        {"id": "assos", "n": "Assos", "lat": 38.38, "lon": 20.44},
        {"id": "paros", "n": "Paros", "lat": 37.09, "lon": 25.13},
        {"id": "rhodes", "n": "Rhodes", "lat": 36.45, "lon": 28.25},
        {"id": "cyprus", "n": "Limassol", "lat": 34.66, "lon": 33.04}]},
    "setup": {"configured": False},
    "lights": {"enabled": True, "list": []},             # WiZ bulbs [{mac, name, ip}], max 4; none: demo lights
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
    lights.tidy(CFG["lights"])


# ---- the backlight (the DSI screen's: /sys/class/backlight/*, group video, no sudo) ----
def backlight(pct, off=False):
    """Never fully 0 (a black screen looks broken), except off=True: the night clock's power button."""
    for d in glob.glob("/sys/class/backlight/*"):
        try:
            mx = int(open(os.path.join(d, "max_brightness")).read())
            with open(os.path.join(d, "brightness"), "w") as f:
                f.write(str(0 if off else max(1, round(mx * pct / 100))))
        except (OSError, ValueError):
            pass


def apply_mode():
    if MODE.get("off"):
        return backlight(0, off=True)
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
    st = {"ssid": None, "state": "disconnected", "ip": None, "signal": None, "hotspot": hot_state()}
    if HOT["on"]:
        st.update(state="hotspot", ip=HS_IP)
        return st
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


SCAN = {"list": []}


def wifi_scan(rescan=False):
    """The networks seen. In hotspot mode the radio is busy: the list from just before it started."""
    if HOT["on"]:
        return SCAN["list"]
    out = ""
    for attempt in range(3 if rescan else 1):     # a rescan right after another is refused: try again, then as is
        rc, out = nm("-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list", "--rescan",
                     "yes" if rescan and attempt < 2 else "auto", timeout=20)
        if rc == 0 and out.strip():
            break
        time.sleep(3)
    seen = {}
    for line in out.splitlines():
        f = split_t(line)
        if len(f) >= 3 and f[0] and f[0] != HS_SSID and (f[0] not in seen or int(f[1] or 0) > seen[f[0]]["signal"]):
            seen[f[0]] = {"ssid": f[0], "signal": int(f[1] or 0), "secure": bool(f[2] and f[2] != "--")}
    if seen or not SCAN["list"]:                  # keep the last good list rather than an empty one
        SCAN["list"] = sorted(seen.values(), key=lambda n: -n["signal"])
    return SCAN["list"]


# ---- the setup hotspot: "Sea Clock", open (no password, Amir 2026-12-01: short-lived), the clock at 10.42.0.1 ----
# Started from the clock's Setup page (5 min, kept alive while a phone has the setup page open), or by itself at
# boot when no Wi-Fi network was ever saved (then it stays until one is). Joining a network ends it.
HS_NAME, HS_SSID, HS_IP, HS_MIN = "seaclock-hotspot", "Sea Clock", "10.42.0.1", 5
HOT = {"on": False, "until": None, "pw": None, "prev": None, "msg": "", "busy": False, "starting": False,
       "auto": False, "phone": 0}


def wifi_dev():
    _, out = nm("-t", "-f", "DEVICE,TYPE", "dev")
    for line in out.splitlines():
        f = split_t(line)
        if len(f) >= 2 and f[1] == "wifi":
            return f[0]
    return "wlan0"


def saved_wifi():
    _, out = nm("-t", "-f", "NAME,TYPE", "con", "show")
    return [f[0] for f in map(split_t, out.splitlines()) if len(f) >= 2 and f[1] == "802-11-wireless" and f[0] != HS_NAME]


def active_wifi():
    _, out = nm("-t", "-f", "NAME,TYPE", "con", "show", "--active")
    for f in map(split_t, out.splitlines()):
        if len(f) >= 2 and f[1] == "802-11-wireless" and f[0] != HS_NAME:
            return f[0]
    return None


def hot_state():
    left = round(HOT["until"] - time.time()) if HOT["on"] and HOT["until"] else None
    return {"on": HOT["on"], "ssid": HS_SSID, "password": HOT["pw"] if HOT["on"] else None, "ip": HS_IP,
            "left": left, "msg": HOT["msg"], "busy": HOT["busy"], "starting": HOT["starting"], "auto": HOT["auto"]}


HSLOCK = threading.Lock()


def hotspot_on(minutes=HS_MIN, auto=False):
    """minutes None: no time limit (no known network in reach). One at a time: a second tap waits."""
    with HSLOCK:
        HOT["starting"] = True
        HOT["auto"] = auto
        try:
            return _hotspot_on(minutes)
        finally:
            HOT["starting"] = False


def _hotspot_on(minutes):
    if HOT["on"]:
        HOT["until"] = time.time() + minutes * 60 if minutes else None
        return True, ""
    wifi_scan(rescan=True)                       # the list for the phone, before the radio turns into a hotspot
    HOT["prev"] = active_wifi()
    HOT["prev_ssid"] = wifi_state()["ssid"] or HOT.get("prev_ssid")
    dev = wifi_dev()
    nm("con", "delete", HS_NAME)
    nm("con", "add", "type", "wifi", "ifname", dev, "con-name", HS_NAME, "autoconnect", "no", "ssid", HS_SSID,
       "802-11-wireless.mode", "ap", "802-11-wireless.band", "bg", "ipv4.method", "shared", "ipv6.method", "ignore")
    rc, out = nm("con", "up", HS_NAME, timeout=30)
    if rc != 0:
        nm("con", "delete", HS_NAME)
        back_on_wifi()
        HOT["msg"] = "hotspot failed: " + out.strip()[-200:]
        return False, HOT["msg"]
    HOT.update(on=True, pw=None, until=time.time() + minutes * 60 if minutes else None, msg="")
    print("hotspot on", flush=True)
    return True, ""


def back_on_wifi():
    if HOT["prev"]:
        rc, _ = nm("con", "up", HOT["prev"], timeout=30)
        if rc == 0:
            return
    nm("dev", "connect", wifi_dev(), timeout=30)   # any saved network in reach


def hotspot_off(rejoin=True):
    nm("con", "down", HS_NAME, timeout=15)
    nm("con", "delete", HS_NAME)
    HOT.update(on=False, until=None, pw=None)
    if not HOT["busy"]:
        HOT["auto"] = False
    print("hotspot off", flush=True)
    if rejoin:
        back_on_wifi()


def on_ssid(ssid, wait=12):
    """Is the clock on that network now? (nmcli's own answer is not trusted: it can fail on a side step, e.g. a
    profile it may not change, after the clock has joined.)"""
    for _ in range(wait):
        st = wifi_state()
        if st["state"] == "connected" and st["ssid"] == ssid:
            return True
        time.sleep(1)
    return False


def connect(ssid, pw):
    """Its own profile "seaclock-<ssid>" (a profile made elsewhere, e.g. by netplan, is never changed); a wrong
    password leaves nothing behind."""
    name = "seaclock-" + ssid
    nm("con", "delete", name)
    sec = ["wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", pw] if pw else []
    nm("con", "add", "type", "wifi", "ifname", wifi_dev(), "con-name", name, "ssid", ssid,
       "connection.autoconnect", "yes", *sec)
    rc, out = nm("con", "up", name, timeout=45)
    ok = on_ssid(ssid)
    if not ok:
        nm("con", "delete", name)
        back_on_wifi() if not HOT["on"] and not HOT["busy"] else None
    return ok, ("" if ok else out.strip()[-300:] or "no answer from the network")


def join(ssid, pw):
    """Join a network. From the hotspot the radio must leave it first: done in the background (the phone loses
    the clock meanwhile); on failure the hotspot comes back with the reason, for the phone to show."""
    if not HOT["on"]:
        JOINING["ssid"] = ssid
        try:
            ok, out = connect(ssid, pw)
        finally:
            JOINING["ssid"] = None
        joined(ssid) if ok else failed(ssid)
        return ok, out

    def run():
        JOINING["ssid"] = ssid
        HOT["busy"] = True
        until, auto = HOT["until"], HOT["auto"]
        hotspot_off(rejoin=False)
        ok, out = False, ""
        for i in range(20):                     # a saved profile for it may join by itself: keep it, never delete it
            st = wifi_state()                   # (2026-12-14: it joined leska, then connect() deleted it and failed)
            if st["state"] == "connected" or (st["state"] == "disconnected" and i >= 6):
                break
            time.sleep(1)
        if st["state"] == "connected" and st["ssid"] == ssid:
            ok = True
        else:
            nm("dev", "wifi", "rescan", timeout=15)
            time.sleep(4)
            ok, out = connect(ssid, pw)
        HOT["busy"] = False
        if ok:
            joined(ssid)
            HOT["auto"] = False
            HOT["msg"] = f"joined {ssid}"
        else:
            hotspot_on(max(1, (until - time.time()) / 60) if until else None, auto=auto)
            HOT["msg"] = f"could not join {ssid}: " + out[-200:]
            failed(ssid)
        JOINING["ssid"] = None
    threading.Thread(target=run, daemon=True).start()
    return None, f"joining {ssid}: the clock leaves the hotspot now"


# ---- the clock's place and time zone (Amir 2026-12-17: it stayed on Cary in Tel Aviv) ----
# Automatic: looked up by the network's public address on each new network (and every 6 h); or picked on the phone.
# The time zone reaches the page through kiosk.sh: Chromium is started with TZ=<the tz file> (no sudo needed);
# a change restarts Chromium.
TZFILE = os.path.join(HERE, "tz")
ZONES = "/usr/share/zoneinfo"
PLACE = {"net": None, "at": 0, "again": True}


def zone_ok(tz):
    if not isinstance(tz, str) or not tz or ".." in tz or tz.startswith("/"):
        return False
    return os.path.isfile(os.path.join(ZONES, tz)) if os.path.isdir(ZONES) else "/" in tz   # (no zoneinfo: a test PC)


def set_tz(tz):
    """The page's time zone; True if it changed (Chromium restarted: kiosk.sh starts it again with the new TZ)."""
    if not zone_ok(tz):
        return False
    try:
        old = open(TZFILE).read().strip()
    except OSError:
        old = ""
    if tz == old:
        return False
    with open(TZFILE, "w") as f:
        f.write(tz + "\n")
    print(f"time zone {old or '(the Pi’s own)'} -> {tz}", flush=True)
    if PORT == 8080:
        subprocess.run(["pkill", "-x", "chromium"], check=False)
    return True


def where():
    """The place of the network's public address: (name, tz) or None. Two free services, no key."""
    import urllib.request
    for url in ("http://ip-api.com/json/?fields=status,city,region,country,countryCode,timezone",
                "https://ipapi.co/json/"):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "sea-clock"}), timeout=8) as r:
                j = json.load(r)
        except (OSError, ValueError):
            continue
        city, tz = j.get("city"), j.get("timezone")
        cc = j.get("countryCode") or j.get("country_code")
        region = j.get("region_code") if "region_code" in j else j.get("region")
        country = j.get("country_name") or j.get("country")
        if city and zone_ok(tz):
            return (f"{city}, {region}" if cc == "US" and region else f"{city}, {country}" if country else city), tz
    return None


def place_now():
    found = where()
    if not found:
        return False
    name, tz = found
    with LOCK:
        if not CFG["clock"].get("auto", True):
            return True
        if CFG["clock"].get("tz") != tz:            # the city by address is often a nearby one (Cary -> Winston-
            CFG["clock"].update(home=name, tz=tz)  # Salem): the name changes only with the time zone
            save()
            print(f"place by the network: {name} ({tz})", flush=True)
    set_tz(tz)
    return True


def place_watch():
    """Automatic place: on each new network, every 6 h, and when automatic is switched on."""
    if CFG["clock"].get("tz"):
        set_tz(CFG["clock"]["tz"])                  # the tz file lost or older than config.json
    while True:
        st = wifi_state()
        net = (st["ssid"] or "wired") if st["state"] == "connected" else None
        if net and CFG["clock"].get("auto", True) and (PLACE["again"] or net != PLACE["net"]
                                                       or time.time() - PLACE["at"] > 6 * 3600):
            if place_now():
                PLACE.update(net=net, at=time.time(), again=False)
            else:
                time.sleep(105)                     # no internet yet: ask again in 2 min
        time.sleep(15)


# ---- updates from GitHub (update.py; Amir 2026-12-17): the Update button, or by itself when update.json says auto ----
UPD = {"latest": None, "checked": 0, "err": ""}


def upd_status():
    try:
        st = json.loads(update.read(update.STATE, "{}"))
    except ValueError:
        st = {}
    busy = st.get("state") in ("downloading", "installing") and time.time() - st.get("at", 0) < 300
    if not UPD["latest"] and st.get("state") == "installed" and st.get("sha") == update.read(update.VERSION):
        UPD.update(latest={"sha": st["sha"], "auto": None, "note": st.get("note", "")}, checked=st.get("at", 0))
    return {"installed": update.read(update.VERSION), "latest": UPD["latest"], "checked": UPD["checked"],
            "err": UPD["err"], "last": st, "busy": busy}


def upd_start():
    if upd_status()["busy"]:
        return False
    update.state(state="downloading", msg="starting")
    with open(os.path.join(HERE, "update.log"), "a") as log:
        subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "update.py"), "install"], cwd=HERE,
                         stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    return True


def upd_check():
    try:
        c = update.check()
        UPD.update(latest={k: c[k] for k in ("sha", "auto", "note")}, checked=int(time.time()), err="")
        return c
    except (OSError, ValueError, KeyError) as e:
        UPD.update(checked=int(time.time()), err=str(e)[:120])
        return None


def update_watch():
    """Every hour (first 3 min after start): a newer commit with auto on is installed by itself."""
    time.sleep(180)
    while True:
        c = upd_check()
        if c and c["auto"] and c["sha"] not in (c["installed"], c["bad"]):
            print(f"update {c['sha'][:7]} by itself: {c['note']}", flush=True)
            upd_start()
        time.sleep(3600)


JOINED = {"ssid": None, "at": 0}       # the last network joined: the clock shows "Connected" for a moment
FAILED = {"ssid": None, "at": 0}       # the last that failed: "Could not join"
JOINING = {"ssid": None}               # joining now: the clock shows "Connecting" and takes no taps


def failed(ssid):
    FAILED.update(ssid=ssid, at=time.time())


def joined(ssid):
    JOINED.update(ssid=ssid, at=time.time())
    with LOCK:
        CFG["setup"]["configured"] = True
        save()


def known_ssids():
    out = set()
    for name in saved_wifi():
        _, ssid = nm("-g", "802-11-wireless.ssid", "con", "show", name)
        if ssid.strip():
            out.add(ssid.strip())
    return out


def retry_known():
    """The auto hotspot (no known network at boot): every few minutes, when no phone is on the setup page, look
    whether a known network is back (the radio cannot search while it is a hotspot: off ~15 s, then on again)."""
    known = known_ssids()
    if not known:
        return
    HOT["busy"] = True
    hotspot_off(rejoin=False)
    time.sleep(2)
    seen = {n["ssid"] for n in wifi_scan(rescan=True)}
    HOT["busy"] = False
    if seen & known:
        rc, _ = nm("dev", "connect", wifi_dev(), timeout=40)
        if rc == 0 and wifi_state()["state"] == "connected":
            print("known network back: " + ", ".join(seen & known), flush=True)
            HOT["auto"] = False
            return
    hotspot_on(None, auto=True)


def nm_ready(wait=60):
    """NetworkManager answering and done with its start-up (at boot the app can start before it: nmcli then
    lists no saved networks, and the clock went to its hotspot while it was joining leska, 2026-12-14)."""
    t0 = time.time()
    while time.time() - t0 < wait:
        rc, out = nm("-t", "-f", "RUNNING,STARTUP", "general")
        if rc == 0 and out.startswith("running") and "starting" not in out:
            return True
        time.sleep(2)
    return False


def boot_check(wait=90):
    """At boot: no Wi-Fi within 90 s (none saved: after 20 s) -> the setup hotspot, the clock opens its Setup page.
    Joining (a saved network being tried) counts as not yet: keep waiting."""
    nm_ready()
    t0 = time.time()
    while time.time() - t0 < (wait if saved_wifi() else 20):
        if wifi_state()["state"] == "connected":
            return
        time.sleep(5)
    print("no Wi-Fi network in reach: setup hotspot", flush=True)
    hotspot_on(None, auto=True)


def hotspot_watch():
    last = time.time()
    while True:
        time.sleep(3)
        if HOT["on"] and HOT["until"] and time.time() > HOT["until"] and not HOT["busy"]:
            hotspot_off()
        if HOT["on"] and HOT["auto"] and not HOT["busy"] and time.time() - last > 240 and time.time() - HOT["phone"] > 120:
            last = time.time()
            retry_known()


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

    def phone_seen(self):
        """A phone (not the clock's own screen) talking to us keeps a timed hotspot alive."""
        if HOT["on"] and self.client_address[0] not in ("127.0.0.1", "::1"):
            HOT["phone"] = time.time()
            if HOT["until"]:
                HOT["until"] = max(HOT["until"], time.time() + HS_MIN * 60)

    def do_GET(self):
        self.phone_seen()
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
                self.reply({**CFG, "joined": JOINED, "failed": FAILED, "joining": JOINING["ssid"]})
        elif path == "/wifi":
            self.reply(wifi_state())
        elif path == "/wifi/scan":
            self.reply(wifi_scan())
        elif path == "/lights":
            page, changed = lights.states(CFG["lights"])
            if changed:                                    # a bulb was found again at a new IP
                with LOCK:
                    save()
            self.reply(page)
        elif path == "/lights/find":
            have = {l["mac"]: l["name"] for l in CFG["lights"]["list"]}
            self.reply([{**b, "name": have.get(b["mac"])} for b in lights.discover()])
        elif path == "/update":
            if "check" in self.query():
                upd_check()
            self.reply(upd_status())
        elif path == "/state":
            self.reply({"ok": True, "up": round(time.time() - START)})
        elif path == "/join":
            q = urllib.parse.parse_qs(self.path.partition("?")[2])
            self.reply(join_page(ssid=q["ssid"][0] if q.get("ssid") else None, other="other" in q).encode(),
                       "text/html; charset=utf-8")
        elif path == "/":
            self.send_response(302)
            self.send_header("Location", "/screen")
            self.end_headers()
        else:
            self.send_error(404)

    def do_POST(self):
        self.phone_seen()
        path = self.path.split("?")[0]
        if path == "/config":
            b = self.body()
            c = b.get("clock") if isinstance(b.get("clock"), dict) else {}
            if "tz" in c and not zone_ok(c["tz"]):
                c.pop("tz")
            with LOCK:
                merge(CFG, b)
                tidy()
                save()
                apply_mode()
                self.reply(CFG)
            if c.get("auto"):
                PLACE["again"] = True                # switched on: look it up now
            if c.get("tz"):
                set_tz(c["tz"])
        elif path == "/update":
            self.reply({"started": upd_start()})
        elif path == "/backlight":
            q = self.query()
            if q.get("off"):                     # the night clock's power button: off until a tap
                MODE["off"] = True
                apply_mode()
            elif q.get("mode") in ("day", "night"):
                MODE["m"], MODE["off"] = q["mode"], False
                apply_mode()
            elif "pct" in q:
                backlight(clamp(float(q["pct"]), 1, 100))
            self.reply({"ok": True, "mode": MODE["m"]})
        elif path == "/lights/set":
            b = self.body()
            self.reply(lights.set_light(CFG["lights"], str(b.get("id", "")), on=b.get("on"), dim=b.get("dim")))
        elif path == "/lights/alloff":
            lights.all_off(CFG["lights"])
            self.reply({"ok": True})
        elif path == "/lights/blink":
            lights.blink(str(self.body().get("ip", "")))
            self.reply({"ok": True})
        elif path == "/wifi":
            b = self.body()
            ssid, pw = str(b.get("ssid", "")), str(b.get("password", ""))
            if not ssid:
                return self.reply({"ok": False, "msg": "no network name"}, code=400)
            ok, msg = join(ssid, pw)
            self.reply({"ok": ok, "msg": msg})
        elif path == "/join":                    # the plain form (no script: phones' sign-in windows)
            n = int(self.headers.get("Content-Length") or 0)
            f = urllib.parse.parse_qs(self.rfile.read(n).decode("utf-8", "replace"))
            ssid = f.get("ssid", [""])[0].strip()
            pw = f.get("password", [""])[0]
            if not ssid:
                return self.reply(join_page("Type the network's name.", other=True).encode(), "text/html; charset=utf-8")
            ok, msg = join(ssid, pw)
            if ok is None:
                body = page_html("Joining " + html.escape(ssid),
                                 f"<p>The clock is leaving its hotspot to join <b>{html.escape(ssid)}</b>.</p>"
                                 "<p>Your phone goes back to its own Wi-Fi. The clock shows the network on its "
                                 "Wi-Fi page when it is on.</p><p class=m>If the password was wrong, the hotspot "
                                 "comes back in about a minute: join “Sea Clock” again to see why.</p>")
            elif ok:
                body = page_html("Joined", f"<p>The clock is on <b>{html.escape(ssid)}</b>.</p>")
            else:
                body = join_page("Could not join: " + msg, ssid=ssid)
            self.reply(body.encode(), "text/html; charset=utf-8")
        elif path == "/hotspot":
            q = self.query()
            if q.get("on") == "1":     # in the background: the network search first takes 5-20 s
                if not HOT["starting"]:
                    args = (None, True) if q.get("auto") == "1" else (float(q.get("min", HS_MIN)),)   # auto: as at boot
                    threading.Thread(target=hotspot_on, args=args, daemon=True).start()
                ok, msg = True, "starting"
            else:
                hotspot_off()
                ok, msg = True, ""
            self.reply({"ok": ok, "msg": msg, "hotspot": hot_state()})
        else:
            self.send_error(404)

    def log_message(self, fmt, *a):
        if self.client_address[0] not in ("127.0.0.1", "::1"):      # phones only (the screen polls all the time)
            print(f"{time.strftime('%H:%M:%S')} {self.client_address[0]} :{self.server.server_port} "
                  f"{self.command} {self.headers.get('Host', '')}{self.path}", flush=True)


def page_html(title, inner):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Sea Clock</title><style>
body{{margin:0;background:#132229;color:#ede4d3;font:17px/1.45 system-ui,-apple-system,sans-serif;padding:22px 18px}}
h1{{font-size:24px;margin:0 0 14px}} .m{{color:#84999f;font-size:15px}} b{{color:#c5a16a}}
a.n{{display:block;background:#1b2d35;border-radius:14px;padding:16px 18px;margin:0 0 8px;color:#ede4d3;text-decoration:none;font-size:19px}}
a.n.o{{background:none;border:1px solid #2a3f48;color:#84999f}}
a.back{{display:block;text-align:center;color:#c5a16a;text-decoration:none;margin-top:18px}}
input[type=text],input[type=password]{{width:100%;box-sizing:border-box;padding:14px;border-radius:12px;border:1px solid #2a3f48;
background:#0f1b21;color:#ede4d3;font:inherit;margin:4px 0 12px}}
button{{width:100%;padding:15px;border:0;border-radius:14px;background:#c5a16a;color:#132229;font:600 18px system-ui,sans-serif}}
.err{{background:#3a2220;color:#f0b8ab;border-radius:12px;padding:12px 14px;margin:0 0 14px}}
</style></head><body><h1>{title}</h1>{inner}</body></html>"""


def join_page(err="", ssid=None, other=False):
    """Two steps, no script: the list of networks (plain), then one network: its password and Join."""
    e = f'<div class="err">{html.escape(err)}</div>' if err else ""
    if ssid is None and not other:
        items = "".join(f'<a class="n" href="/join?ssid={urllib.parse.quote(n["ssid"])}">{html.escape(n["ssid"])}</a>'
                        for n in wifi_scan())
        return page_html("Choose your Wi-Fi", e + (items or '<p class="m">No networks seen.</p>') +
                         '<a class="n o" href="/join?other=1">Other network…</a>')
    name = ('<p class="m">Network name</p><input type="text" name="ssid" autocomplete="off" autocapitalize="none" '
            'autofocus>' if other else f'<input type="hidden" name="ssid" value="{html.escape(ssid, True)}">')
    return page_html(html.escape("Other network" if other else ssid), e +
                     f'<form method="post" action="/join">{name}<p class="m">Password</p>'
                     f'<input type="password" name="password"{"" if other else " autofocus"}>'
                     '<button type="submit">Join</button></form><a class="back" href="/join">‹ All networks</a>')


class Portal(Handler):
    """Port 80: the phone's "is there internet?" check (any address, since on the hotspot every name points here)
    gets the Wi-Fi page, so it opens by itself when the phone joins. Needs seaclock-portal.sh once (sudo).
    On the hotspot that page is the plain form (/join): phones' sign-in windows may not run the setup page's script."""
    KNOWN = set(FILES) | {"/config", "/wifi", "/wifi/scan", "/state", "/join", "/lights", "/lights/find", "/update"}

    def do_GET(self):
        if self.path.split("?")[0] in self.KNOWN:
            return super().do_GET()
        self.phone_seen()
        self.send_response(302)
        self.send_header("Location", f"http://{HS_IP}/join" if HOT["on"] else
                         f"http://{self.headers.get('Host', HS_IP).split(':')[0]}/setup")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()


def portal():
    try:
        ThreadingHTTPServer(("0.0.0.0", 80), Portal).serve_forever()
    except OSError as e:
        print(f"no setup portal on :80 ({e}): run 'sudo sh ~/clock/seaclock-portal.sh' once", flush=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    if PORT == 8080:
        threading.Thread(target=portal, daemon=True).start()
    apply_mode()
    nm("con", "delete", HS_NAME)                 # a hotspot left over from before a restart
    threading.Thread(target=hotspot_watch, daemon=True).start()
    if os.path.exists("/sys/class/net"):
        threading.Thread(target=boot_check, daemon=True).start()
        threading.Thread(target=place_watch, daemon=True).start()
    if PORT == 8080 or os.environ.get("CLOCK_UPDATE_TEST"):
        threading.Thread(target=update_watch, daemon=True).start()
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"desk clock page on :{PORT}", flush=True)
    srv.serve_forever()
