"""sc_chrome_check.py at several display scales; the display goes back to 100 % in a finally block.

sc_scale_chrome.py INSTDIR OUT SCALES   (SCALES: e.g. 125,150)
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\hst-test\scm\vc")


def main(argv):
    instdir, out, scales = argv[1], argv[2], [int(s) for s in argv[3].split(",")]
    from windows_dpi import set_scale
    os.makedirs(out, exist_ok=True)
    log = open(os.path.join(out, "scale-driver.log"), "a", encoding="utf-8")
    failures = 0
    try:
        for index, percent in enumerate(scales):
            log.write(f"{time.strftime('%H:%M:%S')} set {percent}%: {set_scale(percent)}\n")
            log.flush()
            time.sleep(5)
            label = f"p{percent}"
            done = subprocess.run([os.path.join(instdir, "program", "python.exe"), os.path.join(HERE, "sc_chrome_check.py"), "--instdir", instdir,
                                   "--work", os.path.join(out, "work-" + label), "--out", out,
                                   "--port", str(2721 + index), "--label", label],
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
            with open(os.path.join(out, f"run-{label}.log"), "w", encoding="utf-8") as handle:
                handle.write(done.stdout + "\n--- stderr ---\n" + done.stderr)
            failures += done.returncode != 0
    finally:
        log.write(f"{time.strftime('%H:%M:%S')} back to 100%: {set_scale(100)}\n")
        log.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
