"""Pair MSECheck with the person's own Magic Set Editor so Draft shows the cards exactly as MSE draws them.

MSE draws a card from its stylesheet (frame images plus scripts) that live in the MSE install, not in the .mse-set file, so the
only way to get the card as MSE shows it is to ask MSE. It has a command line for that:
    mse.exe --export-images SETFILE "folder/{card.name}.png"
Nothing is uploaded anywhere: MSECheck finds mse.exe on this computer (or the person points to it once, in a normal file
window), runs it on a copy of the set, and shows the pictures it writes. Finished sets are cached by content, so reopening
the same set is instant."""
import hashlib, io, os, re, shutil, subprocess, sys, tempfile, threading, time, zipfile
from .state import ST

JOB = {"state": "idle", "phase": "", "done": 0, "total": 0, "error": "", "dir": "", "key": "", "exe": "", "need": "", "browsing": False}
_EXES = ("mse.exe", "magicseteditor.exe")
_NOWIN = 0x08000000 if os.name == "nt" else 0


def _folder():
    return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "MSECheck")


def _pfile():
    return os.path.join(_folder(), "mse_path.txt")


def _valid(p, need_data=False):
    if not p or not os.path.isfile(p):
        return False
    if os.name == "nt" and os.path.basename(p).lower() not in _EXES:
        return False
    return os.path.isdir(os.path.join(os.path.dirname(p), "data")) if need_data else True


def _cfile():
    return os.path.join(_folder(), "mse_consent.txt")


def consent():
    """True once the person has said MSECheck may find and run their Magic Set Editor."""
    return os.path.isfile(_cfile())


def set_consent(on):
    try:
        if on:
            os.makedirs(_folder(), exist_ok=True)
            open(_cfile(), "w", encoding="utf-8").write("allowed")
        else:
            for f in (_cfile(), _pfile()):
                if os.path.isfile(f):
                    os.remove(f)
            JOB.update(state="idle", phase="", dir="", exe="", error="", need="consent", done=0)
    except Exception:
        pass


def saved_exe():
    try:
        p = open(_pfile(), encoding="utf-8").read().strip().strip('"')
        return p if _valid(p) else ""
    except Exception:
        return ""


def save_exe(p):
    p = (p or "").strip().strip('"')
    if not os.path.isfile(p):
        raise ValueError("That file doesn't exist: %s" % p)
    os.makedirs(_folder(), exist_ok=True)
    open(_pfile(), "w", encoding="utf-8").write(p)


def _ps(script, timeout=25, sta=False):
    try:
        a = ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass"] + (["-STA"] if sta else []) + ["-Command", script]
        return subprocess.run(a, capture_output=True, text=True, timeout=timeout, creationflags=_NOWIN).stdout or ""
    except Exception:
        return ""


def _registry_exe():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, ".mse-set") as k:
            prog = winreg.QueryValue(k, "")
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, prog + r"\shell\open\command") as k:
            cmd = winreg.QueryValue(k, "")
        m = re.match(r'\s*"([^"]+)"', cmd) or re.match(r"\s*(\S+)", cmd)
        return m.group(1) if m and _valid(m.group(1)) else ""
    except Exception:
        return ""


def _running_exe():
    out = _ps("Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(mse|magicseteditor)\\.exe$' } | "
              "Select-Object -ExpandProperty ExecutablePath", 15)
    return next((l.strip() for l in out.splitlines() if _valid(l.strip())), "")


def _shortcut_exe():
    out = _ps("$sh=New-Object -ComObject WScript.Shell; foreach($d in @([Environment]::GetFolderPath('Desktop'),[Environment]::GetFolderPath('CommonDesktopDirectory'),"
              "[Environment]::GetFolderPath('StartMenu'),[Environment]::GetFolderPath('CommonStartMenu'))){ if($d -and (Test-Path $d)){ "
              "Get-ChildItem -Path $d -Filter *.lnk -Recurse -ErrorAction SilentlyContinue | ForEach-Object { $sh.CreateShortcut($_.FullName).TargetPath } } }", 30)
    return next((l.strip() for l in out.splitlines() if os.path.basename(l.strip()).lower() in _EXES and _valid(l.strip())), "")


_SKIP = {"windows", "$recycle.bin", "system volume information", "node_modules", ".git", "appdata", "programdata", "winsxs"}


def _walk(roots, depth):
    for root in roots:
        if not root or not os.path.isdir(root):
            continue
        base = root.rstrip("\\/").count(os.sep)
        for d, dirs, files in os.walk(root):
            if d.count(os.sep) - base >= depth:
                dirs[:] = []
            dirs[:] = [x for x in dirs if x.lower() not in _SKIP]
            for f in files:
                if f.lower() in _EXES:
                    p = os.path.join(d, f)
                    if _valid(p, need_data=True):
                        return p
    return ""


def _search_folders():
    home = os.path.expanduser("~")
    pf = [os.environ.get(v) for v in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432")]
    local = os.environ.get("LOCALAPPDATA")
    drives = [d + ":\\" for d in "CDEFG" if os.path.isdir(d + ":\\")] if os.name == "nt" else []
    return [(pf + [os.path.join(local, "Programs") if local else None] + drives, 3), ([home], 5)]


def locate():
    """Find mse.exe on this computer. Returns '' if it isn't found."""
    p = saved_exe()
    if p:
        return p
    if os.name == "nt":
        for fn in (_registry_exe, _running_exe, _shortcut_exe):
            p = fn()
            if p:
                return p
    else:
        p = shutil.which("magicseteditor") or shutil.which("mse") or ""
        if p:
            return p
    for roots, depth in _search_folders():
        p = _walk(roots, depth)
        if p:
            return p
    return ""


def browse():
    """Let the person point at mse.exe once, in a normal Windows file window. Runs in the background."""
    if JOB["browsing"] or not consent():
        return
    JOB["browsing"] = True

    def run():
        try:
            if os.name != "nt":
                return
            ps = ("Add-Type -AssemblyName System.Windows.Forms; $f=New-Object System.Windows.Forms.Form; $f.TopMost=$true; "
                  "$d=New-Object System.Windows.Forms.OpenFileDialog; $d.Title='Select Magic Set Editor (mse.exe)'; "
                  "$d.Filter='Magic Set Editor (mse.exe)|mse.exe;magicseteditor.exe|Programs (*.exe)|*.exe'; "
                  "if([Environment]::GetFolderPath('ProgramFiles')){ $d.InitialDirectory=[Environment]::GetFolderPath('ProgramFiles') }; "
                  "if($d.ShowDialog($f) -eq 'OK'){ $d.FileName }")
            out = _ps(ps, timeout=600, sta=True).strip().splitlines()
            p = out[-1].strip() if out else ""
            if p and os.path.isfile(p):
                save_exe(p)
                start(force=True)
        finally:
            JOB["browsing"] = False
    threading.Thread(target=run, daemon=True).start()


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
    if JOB["state"] == "running" and JOB["phase"] == "render":
        JOB["done"] = len(f)
    return {"state": JOB["state"], "phase": JOB["phase"], "done": JOB["done"], "total": JOB["total"], "error": JOB["error"], "need": JOB["need"],
            "exe": JOB["exe"] or saved_exe(), "consent": consent(), "key": JOB["key"], "files": f, "browsing": JOB["browsing"], "windows": os.name == "nt"}


def _prune(keep):
    try:
        base = os.path.join(_folder(), "cards")
        dirs = sorted((os.path.join(base, d) for d in os.listdir(base)), key=os.path.getmtime, reverse=True)
        for d in dirs[3:]:
            if os.path.basename(d) != keep:
                shutil.rmtree(d, ignore_errors=True)
    except Exception:
        pass


def start(force=False):
    raw = _set_bytes()
    key = hashlib.sha1(raw).hexdigest()[:12] if raw else ""
    if JOB["state"] == "running":
        return status()
    if not consent():
        JOB.update(state="idle", phase="", need="consent", error="")
        return status()
    out = os.path.join(_folder(), "cards", key) if key else ""
    if not force and out and os.path.isfile(os.path.join(out, ".done")):
        JOB.update(state="done", phase="", dir=out, key=key, error="", need="", total=_count_cards(), done=len(files()) or 0)
        JOB["dir"] = out
        JOB["done"] = len(files())
        return status()
    if not force and JOB["state"] == "done" and JOB["key"] == key and files():
        return status()
    JOB.update(state="idle", phase="", error="", need="", done=0, total=_count_cards(), key=key, dir="")
    if not raw:
        JOB.update(state="error", need="zip", error="MSE can only draw cards from a real .mse-set file. Open the set by choosing the .mse-set file itself.")
        return status()
    JOB.update(state="running", phase="find")

    def run():
        try:
            exe = locate()
            if not exe:
                JOB.update(state="error", need="exe", phase="", error="I couldn't find Magic Set Editor on this computer.")
                return
            JOB.update(exe=exe, phase="render")
            shutil.rmtree(out, ignore_errors=True)
            os.makedirs(out, exist_ok=True)
            JOB["dir"] = out
            tmp = tempfile.mkdtemp(prefix="msecheck_set_")
            setfile = os.path.join(tmp, "set.mse-set")
            open(setfile, "wb").write(raw)
            args = [exe, "--export-images", setfile, out.replace("\\", "/") + "/{card.name}.png"]
            p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=_NOWIN)
            t0 = time.time()
            while p.poll() is None:
                if time.time() - t0 > 3600:
                    p.kill()
                    JOB.update(state="error", need="exe", phase="", error="Magic Set Editor took too long and was stopped.")
                    return
                time.sleep(0.5)
            shutil.rmtree(tmp, ignore_errors=True)
            n = len(files())
            if n == 0:
                JOB.update(state="error", need="exe", phase="", error="Magic Set Editor ran but didn't draw any cards. Is %s the right program?" % os.path.basename(exe))
            else:
                open(os.path.join(out, ".done"), "w").write(str(n))
                JOB.update(state="done", phase="", done=n)
                _prune(key)
        except Exception as e:
            JOB.update(state="error", need="exe", phase="", error="Couldn't run Magic Set Editor: %s" % e)
    threading.Thread(target=run, daemon=True).start()
    return status()


def image_path(name):
    name = os.path.basename(name or "")
    p = os.path.join(JOB["dir"] or "", name)
    return p if JOB["dir"] and name and os.path.isfile(p) else ""
