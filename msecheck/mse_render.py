"""Render the open set's cards with the person's own Magic Set Editor.

MSE draws a card from its stylesheet (frame images plus scripts) that live in the MSE install, not in the .mse-set file,
so the only way to get the card exactly as MSE shows it is to ask MSE. It has a command line for that:
    mse.exe --export-images SETFILE "folder/{card.name}.png"
The images are written to a temporary folder and shown by the Draft simulator."""
import hashlib, io, os, re, shutil, subprocess, sys, tempfile, threading, time, zipfile
from .state import ST

JOB = {"state": "idle", "done": 0, "total": 0, "error": "", "dir": "", "key": "", "exe": "", "need": ""}
_T = {"proc": None}


def _folder():
    return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "MSECheck")


def _pfile():
    return os.path.join(_folder(), "mse_path.txt")


def saved_exe():
    try:
        p = open(_pfile(), encoding="utf-8").read().strip().strip('"')
        return p if p and os.path.isfile(p) else ""
    except Exception:
        return ""


def save_exe(p):
    p = (p or "").strip().strip('"')
    if not os.path.isfile(p):
        raise ValueError("That file doesn't exist: %s" % p)
    os.makedirs(_folder(), exist_ok=True)
    open(_pfile(), "w", encoding="utf-8").write(p)


def _registry_exe():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, ".mse-set") as k:
            prog = winreg.QueryValue(k, "")
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, prog + r"\shell\open\command") as k:
            cmd = winreg.QueryValue(k, "")
        m = re.match(r'\s*"([^"]+)"', cmd) or re.match(r"\s*(\S+)", cmd)
        return m.group(1) if m and os.path.isfile(m.group(1)) else ""
    except Exception:
        return ""


def find_exe():
    p = saved_exe()
    if p:
        return p
    if os.name == "nt":
        p = _registry_exe()
        if p:
            return p
        bases = [os.environ.get(v) for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA", "ProgramW6432")] + ["C:\\", "D:\\"]
        folders = ("Magic Set Editor 2", "Magic Set Editor", "MagicSetEditor2", "MagicSetEditor", "MSE", "Magic Set Editor 2.1")
        for b in filter(None, bases):
            for f in folders:
                for n in ("mse.exe", "magicseteditor.exe"):
                    c = os.path.join(b, f, n)
                    if os.path.isfile(c):
                        return c
        return ""
    return shutil.which("magicseteditor") or shutil.which("mse") or ""


def _set_bytes():
    raw = ST.get("orig") or b""
    return raw if raw and zipfile.is_zipfile(io.BytesIO(raw)) else b""


def _count_cards():
    return len(re.findall(r"^card:\s*$", ST.get("text") or "", re.M))


def files():
    d = JOB["dir"]
    try:
        return sorted(f for f in os.listdir(d) if re.search(r"\.(png|jpe?g|webp|bmp|gif)$", f, re.I)) if d and os.path.isdir(d) else []
    except Exception:
        return []


def status():
    f = files()
    if JOB["state"] == "running":
        JOB["done"] = len(f)
    return {"state": JOB["state"], "done": JOB["done"], "total": JOB["total"], "error": JOB["error"], "need": JOB["need"],
            "exe": JOB["exe"], "key": JOB["key"], "files": f}


def start(force=False):
    raw = _set_bytes()
    key = hashlib.sha1(raw).hexdigest()[:12] if raw else ""
    if JOB["state"] == "running":
        return status()
    if not force and JOB["state"] == "done" and JOB["key"] == key and files():
        return status()
    JOB.update(state="idle", error="", need="", done=0, total=_count_cards(), key=key)
    if not raw:
        JOB.update(state="error", need="zip", error="MSE can only draw cards from a real .mse-set file. Open the set by choosing the .mse-set file itself.")
        return status()
    exe = find_exe()
    if not exe:
        JOB.update(state="error", need="exe", error="Couldn't find Magic Set Editor on this computer.")
        return status()
    tmp = tempfile.mkdtemp(prefix="msecheck_cards_")
    setfile = os.path.join(tmp, "set.mse-set")
    out = os.path.join(tmp, "cards")
    os.makedirs(out)
    open(setfile, "wb").write(raw)
    JOB.update(state="running", dir=out, exe=exe, done=0)

    def run():
        try:
            args = [exe, "--export-images", setfile, out.replace("\\", "/") + "/{card.name}.png"]
            kw = {"creationflags": 0x08000000} if os.name == "nt" else {}
            p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, **kw)
            _T["proc"] = p
            t0 = time.time()
            while p.poll() is None:
                if time.time() - t0 > 1800:
                    p.kill()
                    JOB.update(state="error", need="exe", error="Magic Set Editor took too long and was stopped.")
                    return
                time.sleep(0.5)
            n = len(files())
            if n == 0:
                JOB.update(state="error", need="exe", error="Magic Set Editor ran but didn't write any card images. Make sure %s is the real Magic Set Editor program." % os.path.basename(exe))
            else:
                JOB.update(state="done", done=n)
        except Exception as e:
            JOB.update(state="error", need="exe", error="Couldn't run Magic Set Editor: %s" % e)
    threading.Thread(target=run, daemon=True).start()
    return status()


def image_path(name):
    name = os.path.basename(name or "")
    p = os.path.join(JOB["dir"] or "", name)
    return p if JOB["dir"] and name and os.path.isfile(p) else ""
