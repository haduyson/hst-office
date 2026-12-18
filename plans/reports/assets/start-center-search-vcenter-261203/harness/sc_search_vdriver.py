"""sc_search_vshots.py over display scales, images and themes; the display goes back to 100 % in a finally block.

sc_search_vdriver.py OUT SCALES LABEL=INSTDIR=THEMES ...   (SCALES e.g. 100,125,150 or "keep"; THEMES light,dark)
"""
import ctypes
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\hst-test\scm\vc")


def main(argv):
    out, scales, images = argv[1], argv[2], [a.split("=") for a in argv[3:]]
    os.makedirs(out, exist_ok=True)
    log = open(os.path.join(out, "driver.log"), "a", encoding="utf-8")

    def say(text):
        log.write(f"{time.strftime('%H:%M:%S')} {text}\n")
        log.flush()

    keep = scales == "keep"
    percents = [ctypes.windll.shcore.GetScaleFactorForDevice(0)] if keep else [int(s) for s in scales.split(",")]
    say(f"start scale={ctypes.windll.shcore.GetScaleFactorForDevice(0)}%")
    port = 2661
    try:
        for percent in percents:
            if not keep:
                from windows_dpi import set_scale
                say(f"set {percent}%: {set_scale(percent)}")
                time.sleep(5)
            for label, instdir, themes in images:
                for theme in themes.split(","):
                    name = f"{label}-p{percent}-{theme}"
                    own = sys.executable.lower().split(os.sep + "program" + os.sep)[0]
                    env = {k: v for k, v in os.environ.items()
                           if k.upper() not in ("PYTHONHOME", "PYTHONPATH", "URE_BOOTSTRAP", "UNO_PATH")}
                    env["PATH"] = os.pathsep.join(p for p in env.get("PATH", "").split(os.pathsep)
                                                  if not p.lower().startswith(own))
                    port += 1
                    try:
                        done = subprocess.run([os.path.join(instdir, "program", "python.exe"),
                                               os.path.join(HERE, "sc_search_vshots.py"), "--instdir", instdir,
                                               "--work", os.path.join(out, "work", name), "--out", out, "--label", name,
                                               "--theme", theme, "--port", str(port)] + (["--no-input"] if os.environ.get("SV_NO_INPUT") else []),
                                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                                              timeout=600, env=env)
                        with open(os.path.join(out, f"run-{name}.log"), "w", encoding="utf-8") as handle:
                            handle.write(done.stdout + "\n--- stderr ---\n" + done.stderr)
                        say(f"{name}: exit {done.returncode}")
                    except subprocess.TimeoutExpired:
                        say(f"{name}: timeout")
    finally:
        if not keep:
            from windows_dpi import set_scale
            say(f"back to 100%: {set_scale(100)}")
        say(f"end scale={ctypes.windll.shcore.GetScaleFactorForDevice(0)}%")
        log.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
