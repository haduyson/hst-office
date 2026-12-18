"""sv_measure.py DIR [DIR...]: gaps between the search field's inner edges and the visible ink, per shot."""
import glob, json, os, sys
from PIL import Image

def diff(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))

def measure(png, meta):
    im = Image.open(png).convert("RGB"); px = im.load(); W, H = im.size
    s = meta["scale"]; gx, gy = meta["grab"][:2]; fx, fy, fw, fh = meta["field"]
    x0, y0 = fx - gx, fy - gy
    probe = x0 + fw - round(24 * s); cy = y0 + fh // 2
    fill = px[probe, cy]
    top = cy
    while top > 0 and diff(px[probe, top - 1], fill) <= 9: top -= 1
    bot = cy
    while bot < H - 1 and diff(px[probe, bot + 1], fill) <= 9: bot += 1
    left, right = x0, x0 + fw  # the field's text area (the icon is left of it)
    h = bot - top + 1

    def run(x):
        best = cur = 0
        for y in range(top, bot + 1):
            cur = cur + 1 if diff(px[x, y], fill) > 90 else 0
            best = max(best, cur)
        return best
    # the caret: one unbroken column taller than any glyph's (glyph stems, even with a descender, stay under it)
    caret = {x + d for x in range(left, right) if run(x) >= 0.38 * h for d in (-1, 0, 1)}
    cols = [x for x in range(left, right) if x not in caret]
    rows = [sum(1 for x in cols if diff(px[x, y], fill) > 90) for y in range(top, bot + 1)]
    ink = [i for i, n in enumerate(rows) if n]
    if not ink: return dict(inner=(top, bot), ink=None)
    peak = max(rows); body = [i for i, n in enumerate(rows) if n >= 0.3 * peak]
    it, ib = ink[0], ink[-1]; bt, bb = body[0], body[-1]
    return dict(inner=(top, bot), h=h, gap_top=it, gap_bottom=h - 1 - ib, body_top=bt, body_bottom=h - 1 - bb,
                off_ink=((h - 1 - ib) - it) / 2, off_body=((h - 1 - bb) - bt) / 2)

for d in sys.argv[1:]:
    for js in sorted(glob.glob(os.path.join(d, "*.json"))):
        meta = json.load(open(js))
        if "field" not in meta: continue
        stem = js[:-5]
        for state in meta["shots"]:
            bmp = f"{stem}-{state}.bmp"
            if not os.path.exists(bmp): bmp = f"{stem}-{state}.png"
            if not os.path.exists(bmp): continue
            r = measure(bmp, meta)
            if r.get("ink") is None and "gap_top" not in r:
                print(f"{os.path.basename(stem):28s} {state:24s} inner {r['inner']} no ink"); continue
            print(f"{os.path.basename(stem):28s} {state:24s} h{r['h']:3d} ink gaps top {r['gap_top']:2d} bottom {r['gap_bottom']:2d} (off {r['off_ink']:+.1f})  body gaps {r['body_top']:2d}/{r['body_bottom']:2d} (off {r['off_body']:+.1f})")
