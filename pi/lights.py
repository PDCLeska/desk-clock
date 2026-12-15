"""The clock's lights: Philips WiZ bulbs on the home network (UDP 38899; no account, no cloud, no key), or demo
lights while none are saved (pretend ones, to try the page; Amir 2026-12-15).

Kept in config.json as "lights": {"enabled": true, "list": [{"mac", "name", "ip"}, ...]} (at most 4, in the order
shown on the clock). A bulb is known by its MAC: if it stops answering at its IP (the router gave it a new one after
a power cut), the network is searched and the new IP kept. Based on the nightstand's server/lights.py (WiZ part).
The bulbs must have "Allow local communication" on in the WiZ app.
"""
import json
import socket
import threading
import time

PORT = 38899
MAX = 4
DEMO = [{"id": "demo1", "name": "Desk lamp", "on": True, "dim": 60},
        {"id": "demo2", "name": "Strip", "on": True, "dim": 80},
        {"id": "demo3", "name": "Ceiling", "on": False, "dim": 100}]
_demo = {d["id"]: dict(d) for d in DEMO}
_refound = {"at": 0}


def _udp(ip, msg, timeout=0.8):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(json.dumps(msg).encode(), (ip, PORT))
        data, _ = s.recvfrom(4096)
        return json.loads(data)
    finally:
        s.close()


def _ask(ip, msg, tries=2):
    for _ in range(tries):
        try:
            return _udp(ip, msg)
        except (OSError, ValueError):
            continue
    return None


def discover(timeout=2.4):
    """Every WiZ bulb that answers a broadcast: [{mac, ip, on, dim}], sorted by IP."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.settimeout(0.2)
    found = {}
    try:
        msg = json.dumps({"method": "getPilot", "params": {}}).encode()
        for _ in range(3):
            try:
                s.sendto(msg, ("255.255.255.255", PORT))
            except OSError:
                break
            end = time.time() + timeout / 3
            while time.time() < end:
                try:
                    data, (ip, _) = s.recvfrom(4096)
                    r = json.loads(data).get("result", {})
                except (socket.timeout, ValueError):
                    continue
                if r.get("mac"):
                    found[r["mac"]] = {"mac": r["mac"], "ip": ip, "on": bool(r.get("state")), "dim": r.get("dimming", 100)}
    finally:
        s.close()
    return sorted(found.values(), key=lambda b: tuple(int(x) for x in b["ip"].split(".")))


def _refind(lst):
    """Bulbs that stopped answering: look for their MAC on the network (at most every 30 s). True if an IP changed."""
    if time.time() - _refound["at"] < 30:
        return False
    _refound["at"] = time.time()
    by_mac = {b["mac"]: b["ip"] for b in discover()}
    changed = False
    for l in lst:
        ip = by_mac.get(l["mac"])
        if ip and ip != l.get("ip"):
            l["ip"], changed = ip, True
    return changed


def states(cfg):
    """(page data, changed): {enabled, demo, lights: [{id, name, ok, on, dim}]}; changed = an IP was re-found."""
    lst = cfg["list"]
    if not lst:
        return {"enabled": cfg["enabled"], "demo": True, "lights": [{"ok": True, **d} for d in _demo.values()]}, False
    out = [None] * len(lst)

    def one(i, l):
        r = _ask(l.get("ip", ""), {"method": "getPilot", "params": {}}) if l.get("ip") else None
        r = (r or {}).get("result")
        out[i] = {"id": l["mac"], "name": l["name"], "ok": r is not None,
                  "on": bool(r and r.get("state")), "dim": (r or {}).get("dimming", 100)}

    ts = [threading.Thread(target=one, args=(i, l)) for i, l in enumerate(lst)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(3)
    out = [o or {"id": l["mac"], "name": l["name"], "ok": False, "on": False, "dim": 100} for o, l in zip(out, lst)]
    changed = False
    if not all(o["ok"] for o in out) and _refind(lst):        # someone not answering: a new IP? ask those again
        changed = True
        for i, l in enumerate(lst):
            if not out[i]["ok"]:
                one(i, l)
                out[i] = out[i] or {"id": l["mac"], "name": l["name"], "ok": False, "on": False, "dim": 100}
    return {"enabled": cfg["enabled"], "demo": False, "lights": out}, changed


def set_light(cfg, lid, on=None, dim=None):
    """on: True / False; dim: 10..100 (also turns it on). Returns the light's new state."""
    if lid in _demo:
        d = _demo[lid]
        if dim is not None:
            d["dim"], d["on"] = max(10, min(100, int(dim))), True
        elif on is not None:
            d["on"] = bool(on)
        return {"ok": True, **d}
    l = next((x for x in cfg["list"] if x["mac"] == lid), None)
    if not l:
        return {"id": lid, "ok": False}
    p = {"state": True, "dimming": max(10, min(100, int(dim)))} if dim is not None else {"state": bool(on)}
    r = _ask(l.get("ip", ""), {"method": "setPilot", "params": p}) if l.get("ip") else None
    return {"id": lid, "name": l["name"], "ok": r is not None, "on": p["state"], "dim": p.get("dimming")}


def all_off(cfg):
    if not cfg["list"]:
        for d in _demo.values():
            d["on"] = False
        return
    ts = [threading.Thread(target=set_light, args=(cfg, l["mac"], False)) for l in cfg["list"]]
    for t in ts:
        t.start()
    for t in ts:
        t.join(3)


def blink(ip):
    """Flash a bulb twice (so you know which one it is), then leave it as it was. In the background."""
    def run():
        r = (_ask(ip, {"method": "getPilot", "params": {}}) or {}).get("result")
        if r is None:
            return
        was = bool(r.get("state"))
        for st in (not was, was, not was, was):
            _ask(ip, {"method": "setPilot", "params": {"state": st}}, tries=1)
            time.sleep(0.5)
    threading.Thread(target=run, daemon=True).start()


def tidy(cfg):
    """The saved list: at most 4, each {mac, name, ip}, names up to 20 characters."""
    out, seen = [], set()
    for l in cfg.get("list") or []:
        if not isinstance(l, dict) or not l.get("mac") or l["mac"] in seen:
            continue
        seen.add(l["mac"])
        out.append({"mac": str(l["mac"])[:17], "name": (str(l.get("name") or "").strip() or "Light")[:20],
                    "ip": str(l.get("ip") or "")[:15]})
    cfg["list"] = out[:MAX]
    cfg["enabled"] = bool(cfg.get("enabled", True))
