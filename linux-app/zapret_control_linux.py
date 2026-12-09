#!/usr/bin/env python3
import hashlib
import json
import os
import platform
import queue
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, filedialog
from urllib.request import Request, urlopen
APP = "Zapret Control"
BASE_REPO = "https://github.com/Sergeydigl3/zapret-discord-youtube-linux.git"
SERVICE_NAME = "zapret_discord_youtube"
TG_RELEASE_API = "https://api.github.com/repos/Flowseal/tg-ws-proxy/releases/latest"
TG_ASSET_AMD64 = "TgWsProxy_linux_amd64"
TG_FALLBACK_TAG = "v1.12.0"
TG_FALLBACK_URL = "https://github.com/Flowseal/tg-ws-proxy/releases/download/v1.12.0/TgWsProxy_linux_amd64"
TG_FALLBACK_SHA = "abbd37b12cf0acadeacc893a2d5b2612545b6aa4637863f2008c8503dda29e87"
CONFIG_HOME = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
DATA_HOME = os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
DATA = os.path.join(DATA_HOME, "zapret-control-linux")
CONF = os.path.join(CONFIG_HOME, "zapret-control-linux")
STATE = os.path.join(CONF, "state.json")
TG_DIR = os.path.join(DATA, "tgproxy")
TG_BIN = os.path.join(TG_DIR, "tg-ws-proxy")
TG_PID = os.path.join(TG_DIR, "tg-ws-proxy.pid")
TG_CONF = os.path.join(CONFIG_HOME, "TgWsProxy", "config.json")
TG_LOG = os.path.join(TG_DIR, "tg-ws-proxy.log")
TG_CHECK = os.path.join(CONF, "tgproxy.checked")
AUTOSTART = os.path.join(CONFIG_HOME, "autostart", "zapret-control.desktop")
BASH = shutil.which("bash") or "/bin/bash"
BG = "#0B0D14"
CARD = "#11141C"
CARD2 = "#1A1E28"
RAISED = "#1A1E28"
INPUT = "#0E1118"
HOVER = "#212736"
BORDER = "#232836"
BORDER_SOFT = "#1B1F2A"
BORDER_FOCUS = "#3A4254"
TEXT = "#EEF0F5"
DIM = "#A3A9B8"
MUTED = "#7A8296"
GREEN = "#4CC38A"
RED = "#E5484D"
YELLOW = "#D9A441"
BTN = "#1A1E28"
BTN_H = "#212736"
BTN_ACC = "#EEF0F5"
BTN_ACC_H = "#F7F8FA"
UI_FONT = "DejaVu Sans"
MONO_FONT = "DejaVu Sans Mono"
def ensure_dirs():
    for d in [DATA, CONF, TG_DIR, os.path.dirname(AUTOSTART)]:
        os.makedirs(d, exist_ok=True)

def write_json_atomic(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        return True
    except Exception:
        try:
            if os.path.exists(tmp): os.remove(tmp)
        except Exception:
            pass
        return False

def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def load_state():
    return read_json(STATE)

def save_state(s):
    ensure_dirs()
    write_json_atomic(STATE, s)

def run_cmd(args, cwd=None, timeout=60):
    try:
        p = subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return p.returncode, p.stdout or ""
    except Exception as e:
        return 1, str(e)

def port_open(port, host="127.0.0.1", timeout=0.5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def tg_config():
    return read_json(TG_CONF)

def ensure_tg_conf():
    ensure_dirs()
    cfg = tg_config()
    before = dict(cfg)
    for key, value in {
        "port": 1443,
        "host": "127.0.0.1",
        "buf_kb": 256,
        "pool_size": 4,
        "log_max_mb": 5,
    }.items():
        cfg.setdefault(key, value)
    if not cfg.get("secret"):
        cfg["secret"] = secrets.token_hex(16)
    if cfg != before:
        write_json_atomic(TG_CONF, cfg)
    return cfg

def tg_port():
    try:
        return int(tg_config().get("port", 1443))
    except Exception:
        return 1443

def tg_host():
    value = str(tg_config().get("host", "127.0.0.1") or "127.0.0.1").strip()
    return value or "127.0.0.1"

def tg_secret():
    return str(tg_config().get("secret", "") or "")

def probe_host():
    host = tg_host()
    return "127.0.0.1" if host in ("0.0.0.0", "::", "") else host

def link_host():
    host = tg_host()
    if host not in ("0.0.0.0", "::", "*"):
        return host
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"

def tg_port_open():
    return port_open(tg_port(), probe_host())

def tg_process_running():
    code, _ = run_cmd(["pgrep", "-x", "tg-ws-proxy"], timeout=5)
    return code == 0

def tg_running():
    return tg_port_open() or tg_process_running()

def tg_pid_alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except Exception:
        return False

def tg_pid_matches(pid):
    try:
        with open("/proc/" + str(int(pid)) + "/cmdline", "rb") as f:
            cmdline = f.read().decode("utf-8", "replace")
        return os.path.basename(TG_BIN) in cmdline
    except Exception:
        return False

def stop_tg_process(wait=True):
    pid = None
    try:
        with open(TG_PID, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
    except Exception:
        pass
    if pid and tg_pid_alive(pid) and tg_pid_matches(pid):
        try: os.kill(pid, 15)
        except Exception: pass
    run_cmd(["pkill", "-x", "tg-ws-proxy"], timeout=5)
    if wait:
        for _ in range(20):
            if not tg_process_running() and not tg_port_open():
                break
            time.sleep(0.25)
    try: os.remove(TG_PID)
    except Exception: pass
    return not tg_process_running() and not tg_port_open()

def start_tg_process():
    ensure_tg_conf()
    if not os.path.isfile(TG_BIN):
        return None
    with open(TG_LOG, "a", encoding="utf-8") as lf:
        proc = subprocess.Popen([TG_BIN], cwd=TG_DIR, stdout=lf, stderr=lf, start_new_session=True)
    try:
        with open(TG_PID, "w", encoding="utf-8") as f:
            f.write(str(proc.pid))
    except Exception:
        pass
    return proc

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 256)
            if not chunk: break
            h.update(chunk)
    return h.hexdigest()

def download_file(url, dest):
    req = Request(url, headers={"User-Agent": "ZapretControl/1.0"})
    h = hashlib.sha256()
    with urlopen(req, timeout=60) as response, open(dest, "wb") as f:
        while True:
            chunk = response.read(1024 * 256)
            if not chunk: break
            f.write(chunk)
            h.update(chunk)
    return h.hexdigest()

def tg_asset_name():
    machine = platform.machine().lower()
    if machine in ("x86_64", "amd64"):
        return TG_ASSET_AMD64
    raise RuntimeError("Для архитектуры " + machine + " нет готовой сборки TgProxy Linux.")

def tg_release(fallback=True):
    asset_name = tg_asset_name()
    try:
        req = Request(TG_RELEASE_API, headers={"User-Agent": "ZapretControl/1.0", "Accept": "application/vnd.github+json"})
        with urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8", "replace"))
        tag = str(data.get("tag_name", ""))
        for asset in data.get("assets", []):
            if asset.get("name") != asset_name:
                continue
            digest = str(asset.get("digest", "") or "")
            sha = digest.split(":", 1)[1] if digest.startswith("sha256:") else ""
            if not sha and tag == TG_FALLBACK_TAG:
                sha = TG_FALLBACK_SHA
            if not sha:
                raise RuntimeError("В релизе TgProxy нет SHA-256 для проверки.")
            return tag, str(asset.get("browser_download_url", "")), sha
        raise RuntimeError("В последнем релизе нет сборки " + asset_name + ".")
    except Exception:
        if fallback and asset_name == TG_ASSET_AMD64:
            return TG_FALLBACK_TAG, TG_FALLBACK_URL, TG_FALLBACK_SHA
        raise

def download_tg_binary(log=None, fallback=True):
    tag, url, sha = tg_release(fallback)
    if log:
        log(L("Скачивание TgProxy " + tag + "...", "Downloading TgProxy " + tag + "..."))
    ensure_dirs()
    temp = TG_BIN + ".part"
    try:
        got = download_file(url, temp)
        if got.lower() != sha.lower():
            raise RuntimeError("Контрольная сумма TgProxy не совпала.")
        os.chmod(temp, 0o755)
        os.replace(temp, TG_BIN)
    finally:
        try:
            if os.path.exists(temp): os.remove(temp)
        except Exception:
            pass
    mark_tg_checked()
    return tag

def tg_check_due():
    try:
        with open(TG_CHECK, "r", encoding="utf-8") as f:
            last = int(f.read().strip())
        return time.time() - last >= 86400
    except Exception:
        return True

def mark_tg_checked():
    try:
        ensure_dirs()
        with open(TG_CHECK, "w", encoding="utf-8") as f:
            f.write(str(int(time.time())))
    except Exception:
        pass

def elevated_prefix():
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return []
    if shutil.which("pkexec"):
        return ["pkexec"]
    return []

def prepare_base(dest):
    sh = os.path.join(dest, "service.sh")
    is_root = hasattr(os, "geteuid") and os.geteuid() == 0
    if is_root:
        return run_cmd([BASH, sh, "download-deps", "--default"], cwd=dest, timeout=1800)
    uid = os.getuid() if hasattr(os, "getuid") else 0
    gid = os.getgid() if hasattr(os, "getgid") else 0
    fd, script = tempfile.mkstemp(prefix="zc_base_", suffix=".sh")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(
                "#!/bin/bash\n"
                "set -e\n"
                "dest=\"$1\"\n"
                "owner=\"$2\"\n"
                "trap 'chown -R \"$owner\" \"$dest\" 2>/dev/null || true' EXIT\n"
                "cd \"$dest\"\n"
                "/bin/bash service.sh download-deps --default\n"
            )
        os.chmod(script, 0o700)
        command = elevated_prefix() + [BASH, script, dest, str(uid) + ":" + str(gid)]
        return run_cmd(command, cwd=dest, timeout=1800)
    finally:
        try:
            if os.path.exists(script): os.remove(script)
        except Exception:
            pass

def desktop_quote(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"').replace("`", "\\`").replace("$", "\\$") + '"'

def read_conf_key(path, key):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if line.startswith(key + "="):
                    return line.split("=", 1)[1].strip()
    except Exception:
        pass
    return ""

def write_conf_keys(path, updates):
    lines = []
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.read().splitlines()
    except Exception:
        pass
    out = []
    seen = set()
    for line in lines:
        key = line.split("=", 1)[0] if "=" in line else ""
        if key in updates:
            out.append(key + "=" + str(updates[key]))
            seen.add(key)
        else:
            out.append(line)
    for key, value in updates.items():
        if key not in seen:
            out.append(key + "=" + str(value))
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")
        os.replace(tmp, path)
        return True
    except Exception:
        try:
            if os.path.exists(path + ".tmp"): os.remove(path + ".tmp")
        except Exception:
            pass
        return False

def strategy_names(base):
    items = set()
    custom = os.path.join(base, "custom-strategies")
    repo = os.path.join(base, "zapret-latest")
    for root, allowed in ((custom, None), (repo, ("general", "discord")), (base, ("general",))):
        if not os.path.isdir(root):
            continue
        try:
            for name in os.listdir(root):
                if not name.endswith(".bat") or not os.path.isfile(os.path.join(root, name)):
                    continue
                if allowed is None or name.startswith(allowed):
                    items.add(name)
        except Exception:
            pass
    return sorted(items)

def pick_default_strategy(names):
    for preferred in ("general (ALT).bat", "general.bat", "discord.bat"):
        if preferred in names:
            return preferred
    for name in names:
        if name.startswith("general"):
            return name
    return names[0] if names else ""

def gamefilter_flags(mode):
    mode = (mode or "disabled").lower()
    if mode == "all":
        return "true", "true"
    if mode == "tcp":
        return "true", "false"
    if mode == "udp":
        return "false", "true"
    return "false", "false"

class Lang:
    en = False
    _listeners = []
    @staticmethod
    def s(ru, en):
        return en if Lang.en else ru
    @staticmethod
    def toggle():
        Lang.en = not Lang.en
        for cb in list(Lang._listeners):
            try:
                cb()
            except Exception:
                pass
L = Lang.s
def round_fill(c, x1, y1, x2, y2, r, fill):
    c.create_arc(x1, y1, x1+2*r, y1+2*r, start=90, extent=90, fill=fill, outline=fill)
    c.create_arc(x2-2*r, y1, x2, y1+2*r, start=0, extent=90, fill=fill, outline=fill)
    c.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90, fill=fill, outline=fill)
    c.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90, fill=fill, outline=fill)
    c.create_rectangle(x1+r, y1, x2-r, y2, fill=fill, outline=fill)
    c.create_rectangle(x1, y1+r, x2, y2-r, fill=fill, outline=fill)

def round_outline(c, x1, y1, x2, y2, r, color, width=1):
    c.create_arc(x1, y1, x1+2*r, y1+2*r, start=90, extent=90, style="arc", outline=color, width=width)
    c.create_arc(x2-2*r, y1, x2, y1+2*r, start=0, extent=90, style="arc", outline=color, width=width)
    c.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90, style="arc", outline=color, width=width)
    c.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90, style="arc", outline=color, width=width)
    c.create_line(x1+r, y1, x2-r, y1, fill=color, width=width)
    c.create_line(x1+r, y2, x2-r, y2, fill=color, width=width)
    c.create_line(x1, y1+r, x1, y2-r, fill=color, width=width)
    c.create_line(x2, y1+r, x2, y2-r, fill=color, width=width)

class Card(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1, bd=0)

class Dot(tk.Canvas):
    def __init__(self, parent, color=MUTED):
        super().__init__(parent, width=10, height=10, bg=CARD, highlightthickness=0, bd=0)
        self.create_oval(0, 0, 9, 9, fill="#07090E", outline="")
        self._id = self.create_oval(2, 2, 7, 7, fill=color, outline="")
    def set(self, color):
        self.itemconfig(self._id, fill=color)

class Toggle(tk.Canvas):
    def __init__(self, parent, value=False, command=None):
        super().__init__(parent, width=48, height=24, bg=CARD, highlightthickness=0, bd=0, cursor="hand2")
        self.value = bool(value)
        self.command = command
        self.bind("<Button-1>", self._click)
        self.draw()
    def draw(self):
        self.delete("all")
        fill = "#163A2B" if self.value else INPUT
        border = "#2E6B4E" if self.value else BORDER
        round_fill(self, 1, 1, 47, 23, 11, fill)
        round_outline(self, 1, 1, 47, 23, 11, border)
        knob = 17
        x = 27 if self.value else 3
        self.create_oval(x, 3, x+knob, 3+knob, fill=GREEN if self.value else MUTED, outline="")
    def _click(self, _):
        self.value = not self.value
        self.draw()
        if self.command:
            self.command(self.value)
    def set(self, v):
        self.value = bool(v)
        self.draw()

class LangToggle(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, width=92, height=30, bg=BG, highlightthickness=0, bd=0, cursor="hand2")
        self._pos = 1.0 if Lang.en else 0.0
        self._target = self._pos
        self._anim = None
        self.bind("<Button-1>", lambda e: self._toggle())
        self.draw()
    def _toggle(self):
        Lang.toggle()
    def sync(self):
        self._target = 1.0 if Lang.en else 0.0
        self._animate()
    def _animate(self):
        if self._anim:
            try: self.after_cancel(self._anim)
            except Exception: pass
            self._anim = None
        delta = self._target - self._pos
        if abs(delta) <= 0.02:
            self._pos = self._target
            self.draw()
            return
        self._pos += delta * 0.35
        self.draw()
        self._anim = self.after(16, self._animate)
    def draw(self):
        self.delete("all")
        round_fill(self, 1, 1, 91, 29, 8, INPUT)
        round_outline(self, 1, 1, 91, 29, 8, BORDER)
        seg = 44
        kx = 2 + int(seg * self._pos)
        round_fill(self, kx, 2, kx+seg, 28, 6, "#262C38")
        round_outline(self, kx, 2, kx+seg, 28, 6, "#313849")
        ru_c = TEXT if self._pos < 0.5 else MUTED
        en_c = TEXT if self._pos >= 0.5 else MUTED
        self.create_text(24, 15, text="RU", fill=ru_c, font=(UI_FONT, 8, "bold"))
        self.create_text(68, 15, text="EN", fill=en_c, font=(UI_FONT, 8, "bold"))

class StatusPill(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, width=172, height=30, bg=BG, highlightthickness=0, bd=0)
        self.active = False
        self.draw()
    def set(self, active):
        self.active = bool(active)
        self.draw()
    def draw(self):
        self.delete("all")
        fill = "#121A16" if self.active else CARD
        border = "#24402F" if self.active else BORDER
        round_fill(self, 1, 1, 171, 29, 8, fill)
        round_outline(self, 1, 1, 171, 29, 8, border)
        self.create_oval(13, 11, 21, 19, fill="#07090E", outline="")
        self.create_oval(14, 12, 20, 18, fill=GREEN if self.active else MUTED, outline="")
        text = L("Активен", "Active") if self.active else L("Выключен", "Inactive")
        self.create_text(28, 15, text=text, anchor="w", fill=TEXT if self.active else MUTED, font=(UI_FONT, 9, "bold"))

class Chevron(tk.Canvas):
    def __init__(self, parent, command):
        super().__init__(parent, width=36, height=32, bg=CARD, highlightthickness=0, bd=0, cursor="hand2")
        self.command = command
        self.expanded = True
        self.hover = False
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        self.bind("<Button-1>", lambda e: self.command())
        self.draw()
    def _hover(self, v):
        self.hover = v
        self.draw()
    def set_expanded(self, v):
        self.expanded = bool(v)
        self.draw()
    def draw(self):
        self.delete("all")
        if self.hover:
            round_fill(self, 0, 0, 35, 31, 6, RAISED)
        cx, cy = 18, 16
        color = TEXT if self.hover else DIM
        if self.expanded:
            self.create_line(cx-4, cy+2, cx, cy-2, cx+4, cy+2, fill=color, width=2, capstyle="round", joinstyle="round")
        else:
            self.create_line(cx-4, cy-2, cx, cy+2, cx+4, cy-2, fill=color, width=2, capstyle="round", joinstyle="round")

class NiceBtn(tk.Canvas):
    def __init__(self, parent, text, cmd, accent=False, width=120, height=32):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"), highlightthickness=0, bd=0, cursor="hand2")
        self.text = text
        self.cmd = cmd
        self.accent = accent
        self.hover = False
        self.enabled = True
        self.w = width; self.h = height
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", lambda e: self.cmd() if (self.cmd and self.enabled) else None)
        self.draw()
    def set_text(self, t):
        self.text = t
        self.draw()
    def set_enabled(self, v):
        self.enabled = bool(v)
        self.configure(cursor="hand2" if self.enabled else "arrow")
        self.draw()
    def _set_hover(self, v):
        self.hover = v and self.enabled
        self.draw()
    def draw(self):
        self.delete("all")
        if not self.enabled:
            fill = BTN
            border = BORDER_SOFT
            fg = MUTED
        elif self.accent:
            fill = BTN_ACC_H if self.hover else BTN_ACC
            border = fill
            fg = BG
        else:
            fill = BTN_H if self.hover else BTN
            border = BORDER_FOCUS if self.hover else BORDER
            fg = TEXT
        round_fill(self, 1, 1, self.w-1, self.h-1, 8, fill)
        round_outline(self, 1, 1, self.w-1, self.h-1, 8, border)
        self.create_text(self.w//2, self.h//2, text=self.text, fill=fg, font=(UI_FONT, 9, "bold"))
class SelectBox(tk.Canvas):
    def __init__(self, parent, values=None, variable=None, width=140, height=32, placeholder="", command=None):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"), highlightthickness=0, bd=0, cursor="hand2")
        self.w = width; self.h = height
        self.values = list(values or [])
        self.var = variable or tk.StringVar()
        self.placeholder = placeholder
        self.command = command
        self.hover = False
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", self._open)
        self.var.trace_add("write", lambda *a: self.draw())
        self.draw()
    def _set_hover(self, v):
        self.hover = v
        self.draw()
    def get(self):
        return self.var.get()
    def set(self, v):
        self.var.set(v)
    def set_values(self, vals):
        self.values = list(vals or [])
        if self.var.get() not in self.values:
            self.var.set("")
        self.draw()
    def _open(self, _=None):
        if not self.values:
            return
        m = tk.Menu(self, tearoff=0, bg=CARD2, fg=TEXT, activebackground=HOVER,
                    activeforeground=TEXT, bd=0, relief="flat", font=(UI_FONT, 9))
        for v in self.values:
            m.add_command(label=v, command=lambda v=v: self._pick(v))
        try:
            m.tk_popup(self.winfo_rootx(), self.winfo_rooty() + self.h)
        finally:
            m.grab_release()
    def _pick(self, v):
        self.var.set(v)
        if self.command:
            self.command(v)
    def draw(self):
        self.delete("all")
        border = BORDER_FOCUS if self.hover else BORDER
        round_fill(self, 1, 1, self.w-2, self.h-2, 8, INPUT)
        round_outline(self, 1, 1, self.w-2, self.h-2, 8, border)
        value = self.var.get()
        color = TEXT if value else MUTED
        text = value or self.placeholder
        self.create_text(12, self.h//2, text=text, anchor="w", fill=color, font=(UI_FONT, 9))
        cx, cy = self.w - 16, self.h//2 - 1
        self.create_line(cx-4, cy-2, cx, cy+2, cx+4, cy-2, fill=DIM, width=1.6,
                         capstyle="round", joinstyle="round")
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        global UI_FONT, MONO_FONT
        try:
            families = set(tkfont.families())
            UI_FONT = next((f for f in ("Cantarell", "Inter", "Noto Sans", "DejaVu Sans") if f in families), "TkDefaultFont")
            MONO_FONT = next((f for f in ("Cascadia Mono", "JetBrains Mono", "Noto Sans Mono", "DejaVu Sans Mono", "Liberation Mono") if f in families), "TkFixedFont")
        except Exception:
            pass
        self.title(APP)
        self.geometry("900x958")
        self.configure(bg=BG)
        self.resizable(False, False)
        ensure_dirs()
        ensure_tg_conf()
        self.state = load_state()
        self.base_dir = self.state.get("base_dir") or self._detect_base()
        Lang.en = self.state.get("lang", "ru") == "en"
        self._ui_q = queue.Queue()
        self._svc_busy = False
        self._svc_auto_busy = False
        self._installing = False
        self._tg_lock = threading.Lock()
        self._icon_state = None
        self._build()
        Lang._listeners.append(self.apply_language)
        self.after(80, self._drain_ui)
        self.log(L("Готово.", "Ready."))
        self.refresh_all()
        self.run_checks()
        self.after(2500, self._tick)
        threading.Thread(target=self._auto_update_tg, daemon=True).start()
    def _detect_base(self):
        for c in [os.path.join(DATA, "base"), os.path.expanduser("~/zapret-discord-youtube-linux"), "/opt/zapret"]:
            if os.path.exists(os.path.join(c, "service.sh")):
                return c
        return os.path.join(DATA, "base")
    def lbl(self, parent, text, x, y, size=9, bold=False, color=TEXT, family=None, anchor="w"):
        font = (family or UI_FONT, size, "bold" if bold else "normal")
        w = tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color, font=font, anchor=anchor, justify="left")
        w.place(x=x, y=y)
        return w
    def _build(self):
        hdr = tk.Frame(self, bg=BG)
        hdr.place(x=24, y=12, width=852, height=52)
        tk.Label(hdr, text="ZAPRET", bg=BG, fg=TEXT, font=(UI_FONT, 23, "bold")).place(x=0, y=0)
        self.pill = StatusPill(hdr)
        self.pill.place(x=680, y=6)
        self.lang_toggle = LangToggle(hdr)
        self.lang_toggle.place(x=580, y=6)
        tk.Frame(self, bg=BORDER_SOFT, height=1).place(x=24, y=64, width=852)
        self._service_card()
        self._strategy_card()
        self._checks_card()
        self._settings_card()
        self._telegram_card()
        self._log_area()
    def _service_card(self):
        c = Card(self); c.place(x=24, y=76, width=852, height=132)
        self.power_canvas = tk.Canvas(c, width=64, height=64, bg=CARD, highlightthickness=0, bd=0, cursor="hand2")
        self.power_canvas.place(x=24, y=34)
        self.power_canvas.bind("<Button-1>", lambda e: self.toggle_service())
        self.state_lbl = self.lbl(c, "", 108, 30, 17, True, TEXT)
        self.sub_lbl = self.lbl(c, "", 110, 62, 9, False, DIM, family=MONO_FONT)
        self.btn_restart = NiceBtn(c, L("Перезапустить","Restart"), self.restart_service, False, 130, 32); self.btn_restart.place(x=568, y=26)
        self.btn_folder = NiceBtn(c, L("Папка","Folder"), self.open_folder, False, 118, 32); self.btn_folder.place(x=710, y=26)
        self.lbl_svc_auto = self.lbl(c, L("Автозапуск службы","Service autostart"), 568, 82, 9, False, DIM)
        self.svc_auto = Toggle(c, False, self.on_svc_auto); self.svc_auto.place(x=780, y=80)
    def _strategy_card(self):
        c = Card(self); c.place(x=24, y=220, width=852, height=92)
        self.lbl_strategy = self.lbl(c, L("Стратегия","Strategy"), 24, 14, 9, True, MUTED)
        self.strategy_var = tk.StringVar()
        self.strategy_cb = SelectBox(c, variable=self.strategy_var, width=642, height=32, placeholder=L("Нет стратегий","No strategies"))
        self.strategy_cb.place(x=24, y=42)
        self.btn_apply = NiceBtn(c, L("Применить","Apply"), self.apply_strategy, True, 150, 32); self.btn_apply.place(x=678, y=42)
    def _checks_card(self):
        self.checks_card = Card(self); self.checks_card.place(x=24, y=324, width=852, height=224)
        c = self.checks_card
        body = tk.Frame(c, bg=CARD)
        body.place(x=0, y=0, width=852, height=224)
        self.check_body = body
        self.check_rows = []
        targets = ["YouTube","Discord","Roblox","SoundCloud","Telegram"]
        for i, name in enumerate(targets):
            y = 46 + i*28
            d = Dot(body, MUTED); d.place(x=26, y=y+6)
            self.lbl(body, name, 42, y-5, 10, True, TEXT)
            st = self.lbl(body, L("проверка...","checking..."), 500, y-5, 9, False, DIM, family=MONO_FONT, anchor="e")
            st.place_configure(width=328)
            self.check_rows.append((name,d,st,y))
            if i < 4:
                tk.Frame(body, bg=BORDER_SOFT, height=1).place(x=24, y=y+22, width=804)
        self.btn_check = NiceBtn(body, L("Проверить","Check"), self.run_checks, False, 124, 32); self.btn_check.place(x=24, y=182)
        self.lbl_checks = self.lbl(c, L("Проверка доступа","Access check"), 24, 14, 9, True, MUTED)
        self.chk_toggle = Chevron(c, self.toggle_checks); self.chk_toggle.place(x=792, y=10)
        self.checks_expanded = True
    def _settings_card(self):
        self.settings_card = Card(self); self.settings_card.place(x=24, y=560, width=852, height=128)
        c = self.settings_card
        self.lbl_settings = self.lbl(c, L("Настройки","Settings"), 24, 14, 9, True, MUTED)
        self.lbl(c, "Game Filter", 24, 50, 9, False, DIM)
        self.gf = SelectBox(c, values=["disabled","all","tcp","udp"], width=140, height=32, placeholder="disabled"); self.gf.place(x=116, y=44)
        self.lbl(c, "IPSet Filter", 288, 50, 9, False, DIM)
        self.ipset = SelectBox(c, values=["loaded","none","any"], width=140, height=32, placeholder="loaded"); self.ipset.place(x=380, y=44)
        self.lbl_app_auto = self.lbl(c, L("Автозапуск приложения","App autostart"), 560, 90, 9, False, TEXT)
        self.app_auto = Toggle(c, os.path.exists(AUTOSTART), self.on_app_auto); self.app_auto.place(x=780, y=86)
        self.btn_save = NiceBtn(c, L("Сохранить","Save"), self.save_settings, True, 132, 32); self.btn_save.place(x=24, y=82)
        self.btn_choose = NiceBtn(c, L("Выбрать базу","Choose base"), self.choose_base, False, 150, 32); self.btn_choose.place(x=168, y=82)
    def _telegram_card(self):
        self.tg_card = Card(self); self.tg_card.place(x=24, y=700, width=852, height=112)
        c = self.tg_card
        self.lbl(c, "Telegram / TgProxy", 24, 14, 9, True, MUTED)
        self.tg_dot = Dot(c, MUTED); self.tg_dot.place(x=26, y=48)
        self.tg_status = self.lbl(c, "", 42, 39, 10, True)
        self.lbl_port = self.lbl(c, L("Порт","Port"), 24, 84, 9, False, DIM)
        self.tg_port_var = tk.StringVar(value=str(tg_port()))
        tk.Entry(c, textvariable=self.tg_port_var, bg=INPUT, fg=TEXT, insertbackground=TEXT, relief="flat", highlightthickness=1, highlightbackground=BORDER, highlightcolor=BORDER_FOCUS, font=(MONO_FONT, 10)).place(x=66, y=76, width=84, height=32)
        NiceBtn(c, "OK", self.save_tg_port, False, 48, 32).place(x=158, y=76)
        self.btn_tg_settings = NiceBtn(c, L("Настройки","Settings"), self.tg_settings, False, 110, 32); self.btn_tg_settings.place(x=214, y=76)
        self.btn_tg_start = NiceBtn(c, L("Запустить","Start"), self.start_tg, False, 116, 32); self.btn_tg_start.place(x=472, y=30)
        self.btn_tg_connect = NiceBtn(c, L("Подключить Telegram","Connect Telegram"), self.connect_tg, True, 160, 32); self.btn_tg_connect.place(x=600, y=30)
        self.btn_tg_stop = NiceBtn(c, L("Стоп","Stop"), self.stop_tg, False, 60, 32); self.btn_tg_stop.place(x=768, y=30)
    def _log_area(self):
        self.lbl_log = tk.Label(self, text=L("Журнал","Log"), bg=BG, fg=MUTED, font=(UI_FONT, 9, "bold"))
        self.lbl_log.place(x=24, y=832)
        p = tk.Frame(self, bg=INPUT, highlightbackground=BORDER_SOFT, highlightthickness=1)
        p.place(x=24, y=852, width=852, height=82)
        self.log_panel = p
        self.logw = tk.Text(p, bg=INPUT, fg=DIM, font=(MONO_FONT, 9), relief="flat", bd=0, wrap="word", state="disabled", insertbackground=TEXT)
        self.logw.place(x=16, y=10, width=820, height=62)
        self._log_q = queue.Queue()
        self.after(120, self._drain_log)
    def log(self, msg):
        self._log_q.put(msg)
    def ui(self, func):
        self._ui_q.put(func)
    def _drain_ui(self):
        try:
            while True:
                func = self._ui_q.get_nowait()
                try:
                    func()
                except Exception:
                    pass
        except queue.Empty:
            pass
        self.after(50, self._drain_ui)
    def _drain_log(self):
        try:
            while True:
                m = self._log_q.get_nowait()
                ts = time.strftime("%H:%M:%S")
                self.logw.configure(state="normal")
                self.logw.insert("end", f"{ts}   {m}\n")
                self.logw.see("end")
                self.logw.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(120, self._drain_log)
    def base_path(self): return self.base_dir
    def base_ready(self, path=None):
        base = path or self.base_path()
        nfqws = os.path.join(base, "nfqws")
        return (os.path.isfile(os.path.join(base, "service.sh")) and
                os.path.isfile(nfqws) and os.access(nfqws, os.X_OK) and
                os.path.isdir(os.path.join(base, "zapret-latest")))
    def service_sh(self): return os.path.join(self.base_path(), "service.sh")
    def conf_env(self): return os.path.join(self.base_path(), "conf.env")
    def _draw_power(self, running):
        c = self.power_canvas
        c.delete("all")
        ring = GREEN if running else BORDER
        glyph = GREEN if running else MUTED
        c.create_oval(1, 1, 62, 62, fill=INPUT, outline=ring, width=2)
        c.create_oval(6, 6, 57, 57, outline=BORDER_SOFT)
        c.create_arc(19, 19, 45, 45, start=-55, extent=290, style="arc", outline=glyph, width=2.6)
        c.create_line(32, 14, 32, 27, fill=glyph, width=2.6, capstyle="round")
    def _set_window_icon(self, running):
        if self._icon_state == running:
            return
        try:
            col = GREEN if running else "#787C88"
            img = tk.PhotoImage(width=32, height=32)
            for y in range(32):
                for x in range(32):
                    dx, dy = x-16, y-16
                    if dx*dx + dy*dy <= 196:
                        img.put(col, (x,y))
            self._icon_img = img
            self.iconphoto(False, img)
            self._icon_state = running
        except Exception:
            pass
    def refresh_all(self):
        self.load_strategies()
        self.load_settings()
        self.refresh_state()
    def is_service_installed(self):
        paths = [
            "/etc/systemd/system/" + SERVICE_NAME + ".service",
            "/etc/init.d/" + SERVICE_NAME,
            "/etc/sv/" + SERVICE_NAME,
            "/etc/dinit.d/" + SERVICE_NAME,
        ]
        return any(os.path.exists(path) for path in paths)
    def service_autostart_state(self):
        if os.path.isdir("/run/systemd/system") and shutil.which("systemctl"):
            code, _ = run_cmd(["systemctl", "is-enabled", "--quiet", SERVICE_NAME], timeout=5)
            return code == 0
        if os.path.isdir("/etc/runlevels/default"):
            return os.path.lexists(os.path.join("/etc/runlevels/default", SERVICE_NAME))
        for scan in ("/var/service", "/etc/service", "/service"):
            if os.path.isdir(scan) and os.path.lexists(os.path.join(scan, SERVICE_NAME)):
                return True
        return None
    def set_service_autostart(self, enabled):
        systemctl = shutil.which("systemctl")
        if os.path.isdir("/run/systemd/system") and systemctl:
            args = [systemctl, "enable" if enabled else "disable", SERVICE_NAME]
        elif os.path.isdir("/etc/runlevels/default"):
            rc_update = shutil.which("rc-update") or "/sbin/rc-update"
            args = [rc_update, "add" if enabled else "del", SERVICE_NAME, "default"]
        else:
            return False, L("Автозапуск службы не поддерживается этой системой.", "Service autostart is not supported on this system.")
        code, out = self._run_privileged(args, timeout=60)
        if code != 0:
            return False, (out.strip() or ("code " + str(code)))
        return True, ""
    def is_running(self):
        if not os.path.isfile(self.service_sh()):
            return False
        code, _ = run_cmd(["pgrep", "-x", "nfqws"], timeout=5)
        if code == 0:
            return True
        if os.path.isdir("/run/systemd/system") and shutil.which("systemctl"):
            code, _ = run_cmd(["systemctl", "is-active", "--quiet", SERVICE_NAME], timeout=5)
            return code == 0
        return False
    def refresh_state(self):
        running = self.is_running()
        has_base = self.base_ready()
        self._draw_power(running)
        self.pill.set(running)
        self.state_lbl.configure(text=L("Активен","Active") if running else (L("Служба не найдена","Service not found") if not has_base else L("Выключен","Stopped")), fg=(TEXT if running else (RED if not has_base else TEXT)))
        st = self._read_conf_key('strategy')
        if not has_base:
            self.sub_lbl.configure(text=L("Установите базу zapret в папку ниже","Install zapret base using the button"))
            self.btn_folder.set_text(L("Установить","Install"))
        else:
            self.sub_lbl.configure(text=(L("Служба zapret","zapret service") + (f" • {st}" if st else "")))
            self.btn_folder.set_text(L("Папка","Folder"))
        if not self._svc_auto_busy:
            auto = self.service_autostart_state()
            if auto is not None:
                self.svc_auto.set(auto)
        self._set_window_icon(running)
        self.refresh_tg()
    def load_strategies(self):
        items = strategy_names(self.base_path())
        self.strategy_cb.set_values(items)
        self.btn_apply.set_enabled(bool(items))
        current = self.strategy_var.get().strip()
        if current not in items:
            saved = self._read_conf_key('strategy')
            self.strategy_var.set(saved if saved in items else pick_default_strategy(items))
    def _read_conf_key(self, key):
        return read_conf_key(self.conf_env(), key)
    def _write_conf_keys(self, updates):
        ok = write_conf_keys(self.conf_env(), updates)
        if not ok:
            self.log(L('Ошибка записи conf.env', 'Failed to write conf.env'))
        return ok
    def ensure_conf(self, strategy=None):
        updates = {}
        names = strategy_names(self.base_path())
        current = self._read_conf_key('strategy')
        if not current or (names and current not in names):
            chosen = strategy or self.strategy_var.get().strip() or pick_default_strategy(names)
            if not chosen:
                self.log(L('Не найдены стратегии. Сначала скачайте зависимости.', 'No strategies found. Download dependencies first.'))
                return False
            updates['strategy'] = chosen
        if not self._read_conf_key('interface'):
            updates['interface'] = 'any'
        tcp, udp = gamefilter_flags(self.gf.get() or 'disabled')
        if not self._read_conf_key('gamefiltertcp'):
            updates['gamefiltertcp'] = tcp
        if not self._read_conf_key('gamefilterudp'):
            updates['gamefilterudp'] = udp
        if not self._read_conf_key('firewall_backend'):
            updates['firewall_backend'] = 'auto'
        return self._write_conf_keys(updates) if updates else True
    def apply_strategy(self):
        st = self.strategy_var.get().strip()
        if not st: return
        if self._installing:
            self.log(L('Дождитесь завершения установки.', 'Wait for the installation to finish.')); return
        if not self.base_ready():
            self.install_base(); return
        if not self.ensure_conf(st) or not self._write_conf_keys({'strategy': st}):
            return
        self.log(f"{L('Выбрана стратегия','Selected strategy')}: {st}")
        if self.is_service_installed():
            self.run_service(['service','restart'], after=self.run_checks)
        else:
            self.run_service(['service','install'], after=self.run_checks, elevated=True)
    def _run_privileged(self, args, cwd=None, timeout=180):
        prefix = elevated_prefix()
        if prefix:
            code, out = run_cmd(prefix + args, cwd=cwd, timeout=timeout)
            if code == 0:
                return code, out
        return run_cmd(args, cwd=cwd, timeout=timeout)
    def run_service(self, args, after=None, elevated=False):
        sh = self.service_sh()
        if not os.path.isfile(sh):
            self.log(L("База zapret не найдена. Установите/выберите базу.", "zapret base not found. Install/select base.")); return
        if self._svc_busy:
            self.log(L("Дождитесь завершения текущей операции.", "Wait for the current operation to finish.")); return
        self._svc_busy = True
        def work():
            try:
                self.log("$ bash service.sh " + " ".join(args))
                if elevated:
                    code, out = self._run_privileged([BASH, sh] + args, cwd=os.path.dirname(sh), timeout=180)
                else:
                    code, out = run_cmd([BASH, sh] + args, cwd=os.path.dirname(sh), timeout=180)
                    if code != 0 and hasattr(os, 'geteuid') and os.geteuid() != 0 and shutil.which("pkexec"):
                        self.log(L("Нужны права, пробую pkexec...", "Need privileges, trying pkexec..."))
                        code, out = run_cmd(["pkexec", BASH, sh] + args, cwd=os.path.dirname(sh), timeout=180)
                self.log((out.strip() or f"code {code}")[:4000])
            finally:
                def done():
                    self._svc_busy = False
                    self.refresh_state()
                    if after: after()
                self.ui(done)
        threading.Thread(target=work, daemon=True).start()
    def toggle_service(self):
        if self._installing:
            self.log(L('Дождитесь завершения установки.', 'Wait for the installation to finish.')); return
        if not self.base_ready():
            self.install_base(); return
        if not self.is_service_installed():
            self.run_service(['service','install'], elevated=True); return
        if self.is_running(): self.run_service(['service','stop'])
        else: self.run_service(['service','start'])
    def restart_service(self):
        if self._installing:
            self.log(L('Дождитесь завершения установки.', 'Wait for the installation to finish.')); return
        if not self.base_ready():
            self.install_base(); return
        if not self.is_service_installed():
            self.run_service(['service','install'], elevated=True); return
        self.run_service(['service','restart'])
    def open_folder(self):
        d = self.base_path()
        if not self.base_ready():
            if messagebox.askyesno(APP, L("База zapret не найдена или неполная.\nУстановить автоматически?", "zapret base not found or incomplete.\nInstall automatically?")):
                self.install_base()
            else:
                picked = filedialog.askdirectory(title=L("Выберите папку zapret","Select zapret folder"), initialdir=DATA)
                if picked:
                    if not os.path.isfile(os.path.join(picked, "service.sh")):
                        messagebox.showwarning(APP, L("В папке нет service.sh.", "service.sh was not found in that folder."))
                        return
                    if not self.base_ready(picked):
                        self.install_base(picked)
                        return
                    self.base_dir = picked; self.state['base_dir']=picked; save_state(self.state); self.refresh_all()
            return
        try: subprocess.Popen(['xdg-open', d])
        except Exception:
            try: subprocess.Popen(['gio','open',d])
            except Exception as e: self.log(str(e))
    def install_base(self, dest=None):
        if self._installing:
            self.log(L('Установка уже идёт.', 'Installation is already running.')); return
        self._installing = True
        dest = dest or os.path.join(DATA, 'base')
        gf_mode = self.gf.get()
        def work():
            try:
                self.log(L('Подготовка базы zapret...', 'Preparing zapret base...'))
                if os.path.exists(dest) and not os.path.isfile(os.path.join(dest, 'service.sh')):
                    backup = dest + '.broken-' + time.strftime('%Y%m%d%H%M%S')
                    try: os.replace(dest, backup)
                    except Exception: shutil.rmtree(dest, ignore_errors=True)
                    self.log(L('Повреждённая папка сохранена: ', 'Broken folder saved: ') + backup)
                if not os.path.isdir(dest):
                    part = dest + '.part'
                    if os.path.isdir(part): shutil.rmtree(part, ignore_errors=True)
                    elif os.path.exists(part): os.remove(part)
                    self.log(L('Загрузка базы zapret...', 'Downloading zapret base...'))
                    code, out = run_cmd(['git', 'clone', '--depth', '1', BASE_REPO, part], timeout=900)
                    if code != 0:
                        raise RuntimeError(out.strip() or 'git clone failed')
                    os.replace(part, dest)
                sh = os.path.join(dest, 'service.sh')
                if not os.path.isfile(sh):
                    raise RuntimeError('service.sh not found')
                nfqws = os.path.join(dest, 'nfqws')
                if not os.path.isfile(nfqws) or not os.access(nfqws, os.X_OK) or not os.path.isdir(os.path.join(dest, 'zapret-latest')):
                    self.log(L('Загрузка зависимостей zapret (nfqws + стратегии)...', 'Downloading zapret dependencies (nfqws + strategies)...'))
                    code, out = prepare_base(dest)
                    if code != 0:
                        raise RuntimeError(out.strip() or 'download-deps failed')
                names = strategy_names(dest)
                chosen = pick_default_strategy(names)
                if not chosen:
                    raise RuntimeError('no strategies found')
                conf = os.path.join(dest, 'conf.env')
                updates = {}
                if read_conf_key(conf, 'strategy') not in names:
                    updates['strategy'] = chosen
                if not read_conf_key(conf, 'interface'):
                    updates['interface'] = 'any'
                tcp, udp = gamefilter_flags(gf_mode or 'disabled')
                if not read_conf_key(conf, 'gamefiltertcp'):
                    updates['gamefiltertcp'] = tcp
                if not read_conf_key(conf, 'gamefilterudp'):
                    updates['gamefilterudp'] = udp
                if not read_conf_key(conf, 'firewall_backend'):
                    updates['firewall_backend'] = 'auto'
                if updates and not write_conf_keys(conf, updates):
                    raise RuntimeError('cannot write conf.env')
                self.log(L('Установка службы zapret...', 'Installing zapret service...'))
                code, out = self._run_privileged([BASH, sh, 'service', 'install'], cwd=dest, timeout=300)
                if code != 0:
                    raise RuntimeError(out.strip() or 'service install failed')
                def done():
                    self.base_dir = dest
                    self.state['base_dir'] = dest
                    save_state(self.state)
                    self.log(L('База zapret готова: ', 'zapret base ready: ') + dest)
                    self.refresh_all()
                    self.run_checks()
                self.ui(done)
            except Exception as e:
                msg = str(e)
                self.log(L('Ошибка установки базы: ', 'Base install error: ') + msg)
                self.ui(lambda: messagebox.showerror(APP, L('Не удалось установить базу zapret.\n\n', 'Could not install the zapret base.\n\n') + msg))
            finally:
                self._installing = False
        threading.Thread(target=work, daemon=True).start()
    def toggle_checks(self):
        self.checks_expanded = not self.checks_expanded
        h = 224 if self.checks_expanded else 56
        self.checks_card.place_configure(height=h)
        if self.checks_expanded:
            self.check_body.place(x=0, y=0, width=852, height=224)
        else:
            self.check_body.place_forget()
        shift = 0 if self.checks_expanded else 168
        self.settings_card.place_configure(y=560-shift)
        self.tg_card.place_configure(y=700-shift)
        self.log_panel.place_configure(y=852-shift)
        self.lbl_log.place_configure(y=832-shift)
        self.geometry(f"900x{958-shift}")
        self.chk_toggle.set_expanded(self.checks_expanded)
    def run_checks(self):
        targets=[('YouTube','youtube.com',443),('Discord','discord.com',443),('Roblox','roblox.com',443),('SoundCloud','soundcloud.com',443),('Telegram','telegram.org',443)]
        def work():
            for name,host,port in targets:
                t=time.time()
                try:
                    socket.create_connection((host,port),timeout=4)
                    ms=int((time.time()-t)*1000)
                    res=(GREEN,f"{L('доступно за','reachable in')} {ms} ms")
                except Exception as e:
                    res=(RED,L('недоступно','unreachable')+' • '+(str(e).split(':')[-1].strip()[:30] or 'error'))
                self.ui(lambda n=name,r=res: self._set_check(n,r))
        for _,d,st,_ in self.check_rows:
            d.set(YELLOW); st.config(text=L('проверка...','checking...'), fg=DIM)
        threading.Thread(target=work, daemon=True).start()
    def _set_check(self,name,res):
        for n,d,st,_ in self.check_rows:
            if n==name:
                d.set(res[0]); st.config(text=res[1], fg=(DIM if res[0]==GREEN else ("#E58C90" if res[0]==RED else DIM)))
    def ipset_paths(self):
        lists = os.path.join(self.base_path(), "zapret-latest", "lists")
        path = os.path.join(lists, "ipset-all.txt")
        return path, path + ".backup"
    def get_ipset_mode(self):
        path, _ = self.ipset_paths()
        if not os.path.isfile(path):
            return "any"
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            if "203.0.113.113/32" in content:
                return "none"
            return "any" if not content.strip() else "loaded"
        except Exception:
            return "any"
    def set_ipset_mode(self, mode):
        path, backup = self.ipset_paths()
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if mode == "loaded":
                if os.path.isfile(backup):
                    shutil.copy2(backup, path)
                elif not os.path.isfile(path):
                    raise RuntimeError(L("Нет резервной копии списка IPSet.", "No IPSet list backup found."))
            elif mode == "none":
                if os.path.isfile(path) and not os.path.isfile(backup):
                    shutil.copy2(path, backup)
                with open(path, "w", encoding="utf-8") as f:
                    f.write("203.0.113.113/32\n")
            elif mode == "any":
                if os.path.isfile(path) and not os.path.isfile(backup):
                    shutil.copy2(path, backup)
                with open(path, "w", encoding="utf-8"):
                    pass
            return True
        except Exception as e:
            self.log(L("Ошибка IPSet: ", "IPSet error: ") + str(e))
            return False
    def save_settings(self):
        if self._installing:
            self.log(L('Дождитесь завершения установки.', 'Wait for the installation to finish.')); return
        if not self.base_ready():
            self.log(L('Сначала установите базу zapret.', 'Install the zapret base first.'))
            return
        if not self.ensure_conf():
            return
        tcp, udp = gamefilter_flags(self.gf.get() or 'disabled')
        if not self._write_conf_keys({'gamefiltertcp': tcp, 'gamefilterudp': udp}):
            return
        ipset_ok = self.set_ipset_mode(self.ipset.get())
        self.state['lang'] = 'en' if Lang.en else 'ru'
        save_state(self.state)
        if ipset_ok:
            self.log(L('Настройки сохранены.','Settings saved.'))
        else:
            self.log(L('Настройки сохранены, но IPSet не применён.', 'Settings saved, but IPSet was not applied.'))
        if self.is_running():
            self.run_service(['service','restart'], after=self.run_checks)
        else:
            self.load_settings()
            self.refresh_state()
    def load_settings(self):
        tcp = self._read_conf_key('gamefiltertcp').lower() == 'true'
        udp = self._read_conf_key('gamefilterudp').lower() == 'true'
        if tcp and udp: mode = "all"
        elif tcp: mode = "tcp"
        elif udp: mode = "udp"
        else: mode = "disabled"
        self.gf.set(mode)
        self.ipset.set(self.get_ipset_mode() if os.path.isdir(os.path.join(self.base_path(), "zapret-latest")) else "loaded")
    def choose_base(self):
        picked = filedialog.askdirectory(title=L("Выберите папку zapret","Select zapret folder"), initialdir=os.path.dirname(self.base_path()) or DATA)
        if picked:
            if not os.path.isfile(os.path.join(picked, "service.sh")):
                messagebox.showwarning(APP, L("В папке нет service.sh.", "service.sh was not found in that folder."))
                return
            if not self.base_ready(picked):
                self.install_base(picked)
                return
            self.base_dir = picked; self.state['base_dir']=picked; save_state(self.state)
            self.log(L("Папка базы: ","Base folder: ") + picked); self.refresh_all()
    def on_svc_auto(self, v):
        if self._svc_auto_busy:
            return
        if not self.is_service_installed():
            self.log(L('Сначала установите службу zapret.', 'Install the zapret service first.'))
            self.svc_auto.set(not v)
            return
        self._svc_auto_busy = True
        def work():
            ok, err = self.set_service_autostart(v)
            def done():
                self._svc_auto_busy = False
                if ok:
                    self.log(L('Автозапуск службы включён.' if v else 'Автозапуск службы выключен.',
                               'Service autostart enabled.' if v else 'Service autostart disabled.'))
                else:
                    self.log(L('Ошибка автозапуска службы: ', 'Service autostart error: ') + err)
                    self.svc_auto.set(not v)
                self.refresh_state()
            self.ui(done)
        threading.Thread(target=work, daemon=True).start()
    def on_app_auto(self, v):
        if v:
            if getattr(sys, "frozen", False):
                command = desktop_quote(sys.executable)
            else:
                command = desktop_quote(sys.executable) + " " + desktop_quote(os.path.abspath(sys.argv[0]))
            desk = "[Desktop Entry]\nType=Application\nName=Zapret Control\nExec=" + command + "\nTerminal=false\nX-GNOME-Autostart-enabled=true\n"
            try:
                os.makedirs(os.path.dirname(AUTOSTART), exist_ok=True)
                with open(AUTOSTART,'w',encoding='utf-8') as f: f.write(desk)
                self.log(L('Автозапуск приложения включён.','App autostart enabled.'))
            except Exception as e:
                self.log(str(e)); self.app_auto.set(False)
        else:
            try: os.remove(AUTOSTART)
            except FileNotFoundError: pass
            except Exception as e: self.log(str(e))
            self.log(L('Автозапуск приложения выключен.','App autostart disabled.'))
    def refresh_tg(self):
        p = tg_port()
        ok = tg_port_open()
        active = ok or tg_process_running()
        self.tg_dot.set(GREEN if ok else (YELLOW if active else MUTED))
        if ok:
            self.tg_status.config(text=f"TgProxy {L('работает на','running on')} {probe_host()}:{p}", fg=TEXT)
        elif active:
            self.tg_status.config(text=L("TgProxy запускается...","TgProxy starting..."), fg=TEXT)
        else:
            self.tg_status.config(text=L("TgProxy выключен","TgProxy is off"), fg=DIM)
        self.btn_tg_start.set_text(L("Запустить","Start") if os.path.exists(TG_BIN) else L("Установить","Install"))
    def install_tg(self, then_start=False):
        if not self._tg_lock.acquire(False):
            self.log(L('Операция с TgProxy уже идёт.', 'A TgProxy operation is already running.')); return
        def work():
            ok = False
            try:
                tag = download_tg_binary(self.log)
                self.log(L('TgProxy установлен: ', 'TgProxy installed: ') + tag)
                ok = True
            except Exception as e:
                msg = str(e)
                self.log(L('Ошибка TgProxy: ', 'TgProxy error: ') + msg)
                self.ui(lambda: messagebox.showerror(APP, L('Не удалось установить TgProxy.\n\n', 'Could not install TgProxy.\n\n') + msg))
            finally:
                self._tg_lock.release()
                def done():
                    self.refresh_tg()
                    if ok and then_start:
                        self.start_tg()
                self.ui(done)
        threading.Thread(target=work, daemon=True).start()
    def start_tg(self):
        ensure_tg_conf()
        if not os.path.exists(TG_BIN):
            self.install_tg(True); return
        if tg_port_open() or tg_process_running():
            self.log(L('TgProxy уже запущен.','TgProxy already running.')); self.refresh_tg(); return
        try:
            start_tg_process()
            self.log(L('Запуск TgProxy...','Starting TgProxy...'))
        except Exception as e:
            self.log(L('Ошибка: ','Error: ')+str(e))
            messagebox.showwarning(APP, L('Не удалось запустить TgProxy.\n\n', 'Could not start TgProxy.\n\n') + str(e))
        self.after(1200, self.refresh_tg)
    def stop_tg(self):
        was = tg_running()
        if not was:
            self.log(L('TgProxy уже выключен.','TgProxy is already off.')); self.refresh_tg(); return
        def work():
            stop_tg_process(True)
            self.ui(lambda: (self.log(L('TgProxy остановлен.','TgProxy stopped.')), self.refresh_tg()))
        threading.Thread(target=work, daemon=True).start()
    def restart_tg_async(self):
        if not self._tg_lock.acquire(False):
            self.log(L('Операция с TgProxy уже идёт.', 'A TgProxy operation is already running.')); return
        def work():
            ok = False
            try:
                stop_tg_process(True)
                start_tg_process()
                for _ in range(20):
                    if tg_port_open(): ok = True; break
                    time.sleep(0.25)
                self.log(L('TgProxy перезапущен.' if ok else 'TgProxy не поднялся после перезапуска.',
                           'TgProxy restarted.' if ok else 'TgProxy did not come up after restart.'))
            except Exception as e:
                self.log(L('Ошибка перезапуска TgProxy: ', 'TgProxy restart error: ') + str(e))
            finally:
                self._tg_lock.release()
                self.ui(self.refresh_tg)
        threading.Thread(target=work, daemon=True).start()
    def save_tg_port(self):
        text = (self.tg_port_var.get() or "").strip()
        try:
            p = int(text)
            if p < 1 or p > 65535: raise ValueError()
        except Exception:
            self.log(L('Неверный порт TgProxy.', 'Invalid TgProxy port.'))
            self.tg_port_var.set(str(tg_port()))
            return
        cfg = ensure_tg_conf()
        was = tg_running()
        try:
            old_port = int(cfg.get("port", 1443))
        except Exception:
            old_port = 1443
        cfg['port'] = p
        if not write_json_atomic(TG_CONF, cfg):
            self.log(L('Не удалось сохранить настройки TgProxy.', 'Could not save TgProxy settings.')); return
        self.log(f"{L('Порт TgProxy','TgProxy port')}: {p}")
        if was and p != old_port:
            self.restart_tg_async()
        else:
            self.refresh_tg()
    def tg_settings(self):
        ensure_tg_conf()
        dlg = tk.Toplevel(self)
        dlg.title(L("Настройки TgProxy", "TgProxy settings"))
        dlg.configure(bg=BG)
        dlg.geometry("460x380")
        dlg.resizable(False, False)
        dlg.transient(self)
        cfg = tg_config()
        vars_map = {}
        def add_row(row, label, key, default):
            tk.Label(dlg, text=label, bg=BG, fg=TEXT, font=(UI_FONT, 9)).grid(row=row, column=0, sticky="w", padx=20, pady=7)
            v = tk.StringVar(value=str(cfg.get(key, default)))
            tk.Entry(dlg, textvariable=v, bg=INPUT, fg=TEXT, insertbackground=TEXT, relief="flat", highlightthickness=1, highlightbackground=BORDER, highlightcolor=BORDER_FOCUS, font=(UI_FONT, 9), width=18).grid(row=row, column=1, sticky="w", padx=10, pady=7, ipady=5)
            vars_map[key]=v
        tk.Label(dlg, text=L("Подключение","Connection"), bg=BG, fg=MUTED, font=(UI_FONT, 9, "bold")).grid(row=0,column=0,columnspan=2,sticky="w",padx=20,pady=(18,6))
        add_row(1, L("Порт","Port"), "port", 1443)
        add_row(2, "Host", "host", "127.0.0.1")
        tk.Label(dlg, text=L("Производительность","Performance"), bg=BG, fg=MUTED, font=(UI_FONT, 9, "bold")).grid(row=3,column=0,columnspan=2,sticky="w",padx=20,pady=(12,6))
        add_row(4, L("Пул","Pool"), "pool_size", 4)
        add_row(5, L("Буфер (КБ)","Buffer (KB)"), "buf_kb", 256)
        add_row(6, L("Лог (МБ)","Log (MB)"), "log_max_mb", 5)
        def save():
            was = tg_running()
            changed = False
            def number(key, minimum, maximum):
                try:
                    value = int(vars_map[key].get().strip())
                except Exception:
                    return None
                return value if minimum <= value <= maximum else None
            port = number("port", 1, 65535)
            pool = number("pool_size", 0, 1024)
            buf = number("buf_kb", 4, 1048576)
            log_mb = number("log_max_mb", 1, 1024)
            if port is None or pool is None or buf is None or log_mb is None:
                messagebox.showwarning(APP, L("Проверьте числовые значения.", "Check the numeric values."))
                return
            host = (vars_map["host"].get() or "").strip() or "127.0.0.1"
            for key, value in (("port", port), ("pool_size", pool), ("buf_kb", buf), ("log_max_mb", log_mb), ("host", host)):
                if cfg.get(key) != value:
                    cfg[key] = value
                    changed = True
            if changed and not write_json_atomic(TG_CONF, cfg):
                messagebox.showerror(APP, L("Не удалось сохранить настройки TgProxy.", "Could not save TgProxy settings."))
                return
            self.tg_port_var.set(str(port))
            self.log(L("Настройки TgProxy сохранены.","TgProxy settings saved."))
            dlg.destroy()
            if changed and was:
                self.restart_tg_async()
            else:
                self.refresh_tg()
        btnf = tk.Frame(dlg, bg=BG); btnf.grid(row=7,column=0,columnspan=2,sticky="e",padx=16,pady=18)
        NiceBtn(btnf, L("Сохранить","Save"), save, True, 120, 32).pack(side="right")
        NiceBtn(btnf, L("Отмена","Cancel"), dlg.destroy, False, 100, 32).pack(side="right", padx=8)
    def connect_tg(self):
        if not tg_port_open():
            self.log(L('Сначала запустите TgProxy.','Start TgProxy first.')); return
        secret = tg_secret()
        if not secret:
            self.log(L('Секрет TgProxy ещё не создан. Запустите прокси и повторите.', 'TgProxy secret is not ready. Start the proxy and try again.'))
            return
        if len(secret) == 32 and not secret.startswith("dd"):
            secret = "dd" + secret
        url = f"tg://proxy?server={link_host()}&port={tg_port()}&secret={secret}"
        try:
            subprocess.Popen(['xdg-open', url])
            self.log(L('Открываю подключение в Telegram...','Opening Telegram connection...'))
        except Exception as e:
            self.log(str(e))
    def _auto_update_tg(self):
        if not os.path.isfile(TG_BIN) or not tg_check_due():
            return
        if not self._tg_lock.acquire(False):
            return
        was = False
        try:
            tag, url, sha = tg_release(False)
            if sha256_file(TG_BIN).lower() == sha.lower():
                mark_tg_checked()
                return
            was = tg_running()
            self.log(L('Обновление TgProxy до ', 'Updating TgProxy to ') + tag + '...')
            if was:
                stop_tg_process(True)
            download_tg_binary(self.log, False)
            self.log(L('TgProxy обновлён до ', 'TgProxy updated to ') + tag + '.')
            self.ui(self.refresh_tg)
            if was:
                self.ui(self.start_tg)
        except Exception as e:
            self.log(L('Не удалось проверить обновление TgProxy: ', 'TgProxy update check failed: ') + str(e))
            if was:
                self.ui(self.start_tg)
        finally:
            self._tg_lock.release()
    def apply_language(self):
        self.lang_toggle.sync()
        self.state['lang'] = 'en' if Lang.en else 'ru'
        save_state(self.state)
        self.lbl_strategy.config(text=L("Стратегия","Strategy"))
        self.lbl_checks.config(text=L("Проверка доступа","Access check"))
        self.lbl_settings.config(text=L("Настройки","Settings"))
        self.lbl_svc_auto.config(text=L("Автозапуск службы","Service autostart"))
        self.lbl_app_auto.config(text=L("Автозапуск приложения","App autostart"))
        self.lbl_port.config(text=L("Порт","Port"))
        self.lbl_log.config(text=L("Журнал","Log"))
        self.btn_restart.set_text(L("Перезапустить","Restart"))
        self.btn_apply.set_text(L("Применить","Apply"))
        self.btn_check.set_text(L("Проверить","Check"))
        self.btn_save.set_text(L("Сохранить","Save"))
        self.btn_choose.set_text(L("Выбрать базу","Choose base"))
        self.btn_tg_settings.set_text(L("Настройки","Settings"))
        self.btn_tg_connect.set_text(L("Подключить Telegram","Connect Telegram"))
        self.btn_tg_stop.set_text(L("Стоп","Stop"))
        self.strategy_cb.draw()
        self.gf.draw()
        self.ipset.draw()
        for name,d,st,_ in self.check_rows:
            cur = st.cget('text')
            if cur in ("проверка...","checking..."):
                st.config(text=L("проверка...","checking..."))
        self.refresh_state()
        self.run_checks()
    def _tick(self):
        try: self.refresh_state()
        except Exception: pass
        self.after(3000, self._tick)
if __name__ == '__main__':
    App().mainloop()
