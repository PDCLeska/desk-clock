#!/usr/bin/env python3
"""The clock updates itself from GitHub (Amir 2026-12-17: fixes reach his sister's clock without her).

  python3 update.py check     print what is on GitHub (JSON)
  python3 update.py install   install the newest commit of main now (clockapp.py starts this, detached)

On GitHub: pi/update.json {"auto": true|false, "note": "...", "files": ["clockapp.py", ...]}
  auto true: the clock installs a newer commit by itself (clockapp.py looks every hour);
  false: only the Update button on the phone page installs it.
The files come from one commit (by its id, so no half-old set from the CDN's cache), are checked (Python
compiles, pages are whole), the old ones are kept in .prev/, then the page server restarts. If it does not
answer within a minute the old files go back and that commit is marked bad (never tried again by itself).
State for the phone page: update.state (JSON); the installed commit: version; a log: update.log.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

REPO = os.environ.get("CLOCK_REPO", "PDCLeska/desk-clock")
API = os.environ.get("CLOCK_API", "https://api.github.com")
RAW = os.environ.get("CLOCK_RAW", "https://raw.githubusercontent.com")
PORT = int(os.environ.get("PORT", 8080))
HERE = os.path.dirname(os.path.abspath(__file__))
VERSION, BAD, STATE = (os.path.join(HERE, n) for n in ("version", "update.bad", "update.state"))
PREV, NEW = os.path.join(HERE, ".prev"), os.path.join(HERE, ".new")


def get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "sea-clock", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def read_b(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def write(path, text):
    with open(path + ".tmp", "w") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def state(**kw):
    write(STATE, json.dumps({**kw, "at": int(time.time())}))
    print(time.strftime("%Y-%m-%d %H:%M:%S"), kw, flush=True)


def check():
    """{sha, auto, note, files, installed, bad}; raises OSError/ValueError when GitHub cannot be read."""
    sha = json.loads(get(f"{API}/repos/{REPO}/commits/main"))["sha"]
    spec = json.loads(get(f"{RAW}/{REPO}/{sha}/pi/update.json"))
    return {"sha": sha, "auto": bool(spec.get("auto")), "note": str(spec.get("note", ""))[:200],
            "files": [f for f in spec.get("files", []) if safe(f)],
            "installed": read(VERSION), "bad": read(BAD)}


def safe(name):
    return isinstance(name, str) and name and not name.startswith(("/", ".")) and ".." not in name


def good(name, data):
    """A whole file: Python that compiles, a page that ends, a shell script with its first line."""
    if not data:
        return False
    try:
        if name.endswith(".py"):
            compile(data, name, "exec")
        elif name.endswith(".html"):
            return b"</html>" in data[-200:].lower() or b"</script>" in data[-400:].lower()
        elif name.endswith(".sh"):
            return data.startswith(b"#!")
        elif name.endswith(".json"):
            json.loads(data)
    except (SyntaxError, ValueError):
        return False
    return True


def alive(since, wait=60):
    """The page server answers, and it is the one started at `since` (not an old one still running)."""
    while time.time() - since < wait:
        try:
            s = json.loads(get(f"http://localhost:{PORT}/state", timeout=3))
            if s.get("ok") and s.get("up", 1e9) <= time.time() - since + 2:
                return True
        except (OSError, ValueError):
            pass
        time.sleep(2)
    return False


def run(*cmd):
    if cmd[0] == "pkill" and os.environ.get("CLOCK_PKILL"):        # a test PC: a stand-in for pkill
        cmd = (sys.executable, os.environ["CLOCK_PKILL"], *cmd[1:])
    try:
        subprocess.run(cmd, check=False)
    except OSError:                                    # (no pkill: a test PC)
        pass


def restart_app():
    """Stops the page server and starts it again; returns when it was started (for alive())."""
    run("pkill", "-f", "python3 -u clockapp.py")
    time.sleep(1.5)
    with open(os.path.join(HERE, "clockapp.log"), "a") as log:
        subprocess.Popen([sys.executable, "-u", "clockapp.py"], cwd=HERE, stdout=log, stderr=log,
                         stdin=subprocess.DEVNULL, start_new_session=True, env={**os.environ, "PORT": str(PORT)})
    return time.time()


def put(src_dir, names):
    for n in names:
        src, dst = os.path.join(src_dir, n), os.path.join(HERE, n)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)                  # into the old file: its mode (+x) stays
            if n.endswith((".sh", ".py")):
                os.chmod(dst, 0o755)


def install():
    try:
        c = check()
    except (OSError, ValueError) as e:
        return state(state="failed", msg=f"GitHub not reachable: {e}")
    sha, files = c["sha"], c["files"]
    if not files:
        return state(state="failed", sha=sha, msg="update.json lists no files")
    state(state="downloading", sha=sha, note=c["note"])
    shutil.rmtree(NEW, ignore_errors=True)
    for n in files:
        try:
            data = get(f"{RAW}/{REPO}/{sha}/pi/{n}")
        except OSError as e:
            return state(state="failed", sha=sha, msg=f"{n}: {e}")
        if not good(n, data):
            return state(state="failed", sha=sha, msg=f"{n} is not whole: not installed")
        os.makedirs(os.path.dirname(os.path.join(NEW, n)), exist_ok=True)
        with open(os.path.join(NEW, n), "wb") as f:
            f.write(data)
    shutil.rmtree(PREV, ignore_errors=True)            # the files now on the clock: back if the new ones fail
    os.makedirs(PREV)
    for n in files:
        if os.path.exists(os.path.join(HERE, n)):
            os.makedirs(os.path.dirname(os.path.join(PREV, n)), exist_ok=True)
            shutil.copyfile(os.path.join(HERE, n), os.path.join(PREV, n))
    old = c["installed"]
    changed = [n for n in files if read_b(os.path.join(NEW, n)) != read_b(os.path.join(HERE, n))]
    state(state="installing", sha=sha, note=c["note"], changed=changed)
    put(NEW, files)
    write(VERSION, sha)
    if alive(restart_app()):
        run("pkill", "-x", "chromium")                 # the screen: kiosk.sh starts it again
        state(state="installed", sha=sha, note=c["note"], changed=changed,
              msg="kiosk.sh changed: takes effect at the next restart" if "kiosk.sh" in changed else "")
    else:
        put(PREV, files)
        write(VERSION, old)
        write(BAD, sha)
        ok = alive(restart_app())
        state(state="rolled back", sha=sha, note=c["note"],
              msg="the new version did not start: the old one is back" + ("" if ok else " (and is not answering)"))
    shutil.rmtree(NEW, ignore_errors=True)


if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1:] == ["check"]:
        print(json.dumps(check(), indent=1))
    elif sys.argv[1:] == ["install"]:
        with open(os.path.join(HERE, "update.log"), "a") as log:
            sys.stdout = log
            install()
    else:
        print(__doc__)
