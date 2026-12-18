"""Screen grabs of the Start Center's search field as a user sees it, typed with real keyboard input (console session).

sc_search_vshots.py --instdir DIR --work DIR --out DIR --label NAME [--theme light|dark] [--port N]
For each state (placeholder before/after focus, several texts focused and unfocused) writes OUT/LABEL-STATE.bmp
(the field and a margin, screen pixels) and OUT/LABEL.json with the field's screen box and the grab origin.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sc_chrome_check as c  # noqa: E402 - after sys.path

TEXTS = [("plain", "Hop thu bao cao"), ("tieng-viet", "Tiếng Việt"), ("hop-thu", "Hộp thư"),
         ("marks", "ỹ ợ ặ Ầ gjpqy")]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--instdir", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    parser.add_argument("--port", type=int, default=2650)
    parser.add_argument("--no-input", action="store_true",
                        help="a session without the console (disconnected): PrintWindow shots, text and focus through "
                             "accessibility instead of keyboard and mouse")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    import hst_gui_windows
    import windows_gui_dialogs
    import uno
    TEXT = uno.getConstantByName("com.sun.star.accessibility.AccessibleRole.TEXT")
    config = list(c.NO_PROMPTS) + [("/org.openoffice.Office.Common/Appearance", "ApplicationAppearance",
                                    "2" if args.theme == "dark" else "1")]
    result = {"label": args.label, "theme": args.theme, "shots": {}}
    office = hst_gui_windows.Office(args.instdir, args.work, args.port, config=config, ui=True)
    office.start()
    try:
        frame = office.desktop().findFrame("_blank", 0)
        container = frame.getContainerWindow()
        module = office.smgr.createInstanceWithArgumentsAndContext("com.sun.star.frame.StartModule", (container,),
                                                                   office.ctx)
        frame.setComponent(module, module)
        module.attachFrame(frame)
        container.setVisible(True)
        time.sleep(3)
        hwnd = windows_gui_dialogs.dialog_hwnd(container)
        scale = (c.user32.GetDpiForWindow(hwnd) or 96) / 96.0
        result["scale"] = scale
        c.user32.ShowWindow(hwnd, 9)
        c.user32.SetWindowPos(hwnd, None, int(40 * scale), int(10 * scale), int(1100 * scale), int(680 * scale), 0x14)
        time.sleep(2)
        result["front"] = c.front(hwnd)
        field = None
        for context in c.a11y_nodes(container):
            try:
                if context.getAccessibleRole() == TEXT:
                    field = context
                    break
            except Exception:  # noqa: BLE001 - a node disposed while walking
                continue
        if field is None:
            print("no search field in the accessible tree", flush=True)
            return 1
        point, size = field.getLocationOnScreen(), field.getSize()
        box = [point.X, point.Y, size.Width, size.Height]
        result["field"] = box
        margin = round(16 * scale)
        grab_box = [box[0] - round(48 * scale), box[1] - margin, box[0] + box[2] + margin, box[1] + box[3] + margin]
        result["grab"] = grab_box
        park = (box[0] + box[2] + round(200 * scale), box[1] - round(80 * scale))  # a neutral spot, no hover

        if args.no_input:
            result["grab"] = c.rect(hwnd)

        def shoot(state):
            if args.no_input:
                time.sleep(0.8)
                import subprocess
                subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                                os.path.join(HERE, "coat-window-shot.ps1"), "-Hwnd", str(hwnd),
                                "-Path", os.path.join(args.out, f"{args.label}-{state}.png")],
                               capture_output=True, timeout=120)
            else:
                c.mouse_to(*park)
                time.sleep(0.5)
                c.grab(os.path.join(args.out, f"{args.label}-{state}.bmp"), grab_box)
            result["shots"][state] = {"focused": field.getAccessibleStateSet() is not None and _focused(field),
                                      "text": _text(field)}

        shoot("initial")
        if args.no_input:
            shoot("placeholder-unfocused")
            field.grabFocus()
            for name, text in [("placeholder", "")] + TEXTS:
                field.setText(text)
                shoot(f"{name}-focused")
            field.setText("")
            return 0
        if result["shots"]["initial"]["focused"]:
            c.press(0x09)  # Tab: the focus away from the field first
            time.sleep(0.5)
        shoot("placeholder-unfocused")
        c.click(box[0] + box[2] // 2, box[1] + box[3] // 2)
        shoot("placeholder-focused")
        for name, text in TEXTS:
            c.press(0x11, 0x41)
            c.press(0x08)
            c.type_text(text)
            shoot(f"{name}-focused")
            c.press(0x09)
            time.sleep(0.5)
            shoot(f"{name}-unfocused")
            c.click(box[0] + box[2] // 2, box[1] + box[3] // 2)
        c.press(0x11, 0x41)
        c.press(0x08)
        c.user32.SetWindowPos(hwnd, c.wintypes.HWND(-2), 0, 0, 0, 0, 0x3 | 0x10)
    finally:
        with open(os.path.join(args.out, f"{args.label}.json"), "w", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=1)
        office.stop()
    print(f"{args.label}: {len(result['shots'])} shots", flush=True)
    return 0


def _focused(field):
    try:
        import uno
        focused = uno.getConstantByName("com.sun.star.accessibility.AccessibleStateType.FOCUSED")
        return bool(field.getAccessibleStateSet() & focused)
    except Exception:  # noqa: BLE001 - an older build's state set API
        return None


def _text(field):
    try:
        return field.getText()
    except Exception:  # noqa: BLE001 - not an XAccessibleText
        return None


if __name__ == "__main__":
    sys.exit(main())
