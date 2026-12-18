#!/usr/bin/env python3
"""Linux (Xvfb, gtk3) screenshots of the AutoCorrect switches and button: run inside dbus + at-spi.
usage: linux_shots.py SOFFICE PROFILE_DIR SHOT_DIR TAG"""
import os, subprocess, sys, time
import pyatspi

soffice, profile, shots, tag = sys.argv[1:5]
os.makedirs(shots, exist_ok=True)
log = open(os.path.join(shots, f"{tag}-log.txt"), "a", encoding="utf-8")
def say(m): log.write(f"{time.strftime('%H:%M:%S')} {m}\n"); log.flush()
def shot(name):
    subprocess.run(["import", "-window", "root", os.path.join(shots, f"{tag}-{name}.png")], check=False); say(f"shot {name}")
def keys(*k): subprocess.run(["xdotool", "key", "--delay", "120", *k], check=False); time.sleep(0.8)
def type_text(t): subprocess.run(["xdotool", "type", "--delay", "120", "--", t], check=False); time.sleep(0.8)

def app():
    for _ in range(90):
        d = pyatspi.Registry.getDesktop(0)
        for a in d:
            if a and a.name and ("soffice" in a.name.lower() or "hst" in a.name.lower()):
                return a
        time.sleep(2)
    return None

def find(root, name, depth=0):
    try:
        if root.name == name and root.getState().contains(pyatspi.STATE_SHOWING):
            return root
        if depth > 40:
            return None
        for c in root:
            if c is None:
                continue
            r = find(c, name, depth + 1)
            if r:
                return r
    except Exception:
        return None
    return None

def click(a, name, tries=5):
    for _ in range(tries):
        e = find(a, name)
        if e:
            x, y, w, h = e.queryComponent().getExtents(pyatspi.DESKTOP_COORDS)
            subprocess.run(["xdotool", "mousemove", str(x + w // 2), str(y + h // 2), "click", "1"], check=False)
            time.sleep(1.2); say(f"clicked {name!r} at {x},{y} {w}x{h}"); return True
        time.sleep(1)
    say(f"NOT FOUND {name!r}"); return False

env = dict(os.environ, SAL_USE_VCLPLUGIN="gtk3")
url = "file://" + profile
p = subprocess.Popen([soffice, f"-env:UserInstallation={url}", "--norestore", "--nologo", "--writer"], env=env)
time.sleep(15)
a = app()
say(f"app {a.name if a else None}")
if a and find(a, "Đóng"):
    click(a, "Đóng"); time.sleep(3)
out = subprocess.run(["xdotool", "search", "--onlyvisible", "--name", "Writer|Tài liệu"], capture_output=True, text=True).stdout.split()
say(f"windows {out}")
if out:
    wid = out[-1]
    subprocess.run(["xdotool", "windowsize", wid, "1600", "1000", "windowmove", wid, "0", "0", "windowfocus", wid], check=False)
time.sleep(3)
shot("start")
if a:
    click(a, "Xem lại"); shot("review-tab")
    click(a, "Tự sửa"); shot("tu-sua-menu")
    if os.environ.get("TURN_ON") == "1":
        click(a, "Danh sách dấu đầu dòng và đánh số tự động")
    else:
        keys("Escape")
    time.sleep(1)
    keys("Escape")
    type_text("1. abc"); keys("Return"); time.sleep(2); shot("list-and-button")
    if click(a, "Tùy chọn tự sửa", tries=2) or (subprocess.run(["xdotool", "mousemove", "465", "335", "click", "1"]) and False) or True:
        time.sleep(1.5); shot("button-menu")
        if click(a, "Hoàn tác đánh số tự động"):
            shot("undone")
        else:
            keys("Down", "Return"); time.sleep(1.5); shot("undone-by-key")
    type_text("x"); shot("typing-goes-on")
    keys("Return"); type_text("- abc"); keys("Return"); time.sleep(2); shot("bullets-button")
keys("ctrl+q"); time.sleep(3)
click(a, "Không lưu", tries=3) if a else None
try:
    p.wait(timeout=30)
except subprocess.TimeoutExpired:
    p.terminate(); say("terminated own soffice")
say("done")
