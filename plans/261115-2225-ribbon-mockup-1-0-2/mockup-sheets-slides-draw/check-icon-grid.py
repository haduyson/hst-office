"""Icon grid audit for the Slides and Draw mock-ups: every tab x 1366/1485/1920.
Rules (Writer mock-up grid): per group, small-button icons sit on one row system (same top y per row, +-0.5 px);
icons stacked in one column share left x; icon-only and labelled buttons put the icon at the same x inside the column;
large buttons: icon tops equal and label first-line baselines equal within the tab."""
import sys, json
from playwright.sync_api import sync_playwright
EXE='/root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell'
JS = r'''(args) => { const [tab, w] = args; const m = window.__mock || main; m.setMode('full'); m.showTab(tab); m.setWidth(w);
  const out = []; const rr = m.root.getBoundingClientRect(); const k = rr.width / m.root.offsetWidth || 1;
  const R = el => { const b = el.getBoundingClientRect(); return {x: (b.left - rr.left) / k, y: (b.top - rr.top) / k, w: b.width / k, h: b.height / k}; };
  const name = el => { const b = el.closest('[data-cmd]'); return b ? (b.getAttribute('aria-label') || b.dataset.cmd) : '?'; };
  const bigTops = [], bases = [];
  m.root.querySelectorAll('[data-main] .hw-grp').forEach(g => { const gname = g.querySelector('.hw-cap') ? g.querySelector('.hw-cap').firstChild.textContent.trim() : g.dataset.g;
    const body = g.querySelector('.hw-grp-body'); if (!body) return; const by = R(body).y;
    // small icons (img or placeholder span inside .hw-sb .m)
    const smalls = [...body.querySelectorAll('.hw-sb .m > :first-child')].map(i => ({n: name(i), r: R(i), col: i.closest('.hw-col'), sb: i.closest('.hw-sb')}));
    // row system: tops relative to body
    const tops = [...new Set(smalls.map(s => Math.round((s.r.y - by) * 2) / 2))].sort((a, b) => a - b);
    for (let i = 1; i < tops.length; i++) if (tops[i] - tops[i - 1] > 0.5 && tops[i] - tops[i - 1] < 20) {
      const a = smalls.filter(s => Math.abs(s.r.y - by - tops[i - 1]) < 0.3).map(s => s.n), b = smalls.filter(s => Math.abs(s.r.y - by - tops[i]) < 0.3).map(s => s.n);
      out.push(`${gname}: hàng lệch ${(tops[i] - tops[i-1]).toFixed(1)} px: [${a.join(', ')}] / [${b.join(', ')}]`); }
    // the 3 fixed rows (Writer grid): icon tops at 4, 30, 56 from the body top; a 2-row block (rows2) at 13.3 and 46.7.
    const fixed3 = [4, 30, 56], fixed2 = [13.3, 46.7];
    const in3 = smalls.filter(s => fixed3.some(t => Math.abs(s.r.y - by - t) <= 0.5)), in2 = smalls.filter(s => fixed2.some(t => Math.abs(s.r.y - by - t) <= 0.6));
    const off = smalls.filter(s => !in3.includes(s) && !in2.includes(s));
    if (off.length) out.push(`${gname}: ngoài hàng cố định: ${off.map(s => s.n + '@' + (s.r.y - by).toFixed(1)).join(', ')}`);
    if (in3.length && in2.length) out.push(`${gname}: trộn hệ 3 hàng [${in3.map(s => s.n).join(', ')}] với hệ 2 hàng [${in2.map(s => s.n).join(', ')}]`);
    // columns: same x
    const cols = new Map(); smalls.forEach(s => { if (!s.col) return; if (!cols.has(s.col)) cols.set(s.col, []); cols.get(s.col).push(s); });
    cols.forEach(list => { const xs = list.map(s => s.r.x); if (Math.max(...xs) - Math.min(...xs) > 0.5) out.push(`${gname}: cột lệch x ${(Math.max(...xs) - Math.min(...xs)).toFixed(1)} px: ${list.map(s => s.n + '@' + s.r.x.toFixed(1)).join(', ')}`); });
    // icon position inside its button box (icon-only vs labelled, with or without ▾)
    smalls.forEach(s => { const b = R(s.sb); const dx = s.r.x - b.x, dy = s.r.y - b.y; if (Math.abs(dy - 4) > 0.5 || Math.abs(dx - 4) > 0.5) out.push(`${gname}: ${s.n}: biểu tượng lệch trong nút (x ${dx.toFixed(1)}, y ${dy.toFixed(1)}; chuẩn 4, 4)`); });
    smalls.forEach(s => { if (Math.abs(s.r.w - 16) > 0.5 || Math.abs(s.r.h - 16) > 0.5) out.push(`${gname}: ${s.n}: biểu tượng nhỏ ${s.r.w.toFixed(1)}×${s.r.h.toFixed(1)} (chuẩn 16×16)`); });
    body.querySelectorAll('.hw-lb .slot32 > :first-child').forEach(i => { const r = R(i), sr = R(i.parentElement); if (Math.abs((r.x + r.w / 2) - (sr.x + sr.w / 2)) > 0.5 || Math.abs((r.y + r.h / 2) - (sr.y + sr.h / 2)) > 0.5) out.push(`${gname}: ${name(i)}: biểu tượng lớn lệch tâm ô 32 px`); });
    body.querySelectorAll('.hw-lb').forEach(b => { const s = b.querySelector('.slot32'); const l = b.querySelector('.lbl'); bigTops.push([name(b), R(s).y - by]);
      const rg = document.createRange(); rg.selectNodeContents(l); const rects = rg.getClientRects(); if (rects.length) bases.push([name(b), (rects[0].bottom - rr.top) / k - by]); });
  });
  const bt = [...new Set(bigTops.map(x => x[1].toFixed(1)))]; if (bt.length > 1) out.push(`nút lớn: đỉnh biểu tượng khác nhau: ${bigTops.map(x => x[0] + '@' + x[1].toFixed(1)).join(', ')}`);
  const bb = [...new Set(bases.map(x => x[1].toFixed(1)))]; if (bb.length > 1) out.push(`nút lớn: đường chân chữ khác nhau: ${bases.map(x => x[0] + '@' + x[1].toFixed(1)).join(', ')}`);
  return out; }'''
pages = sys.argv[1:]
total = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    for src in pages:
        pg = b.new_page(viewport={'width': 2000, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + src); pg.wait_for_timeout(3500)
        tabs = pg.evaluate('Object.keys(TABS)')
        for t in tabs:
            for w in (1366, 1485, 1920):
                for d in pg.evaluate(JS, [t, w]):
                    total += 1; print(f'{src.rsplit("/",1)[1]} {t}@{w}: {d}')
        if errs: print('JS errors', errs); total += 1
        pg.close()
    b.close()
print('TOTAL', total)
sys.exit(1 if total else 0)
