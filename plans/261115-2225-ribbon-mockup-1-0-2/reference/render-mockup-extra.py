import json, sys
from playwright.sync_api import sync_playwright
src = sys.argv[1]; out = sys.argv[2]
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome')
    pg = b.new_page(viewport={'width': 2100, 'height': 1200})
    pg.goto('file://' + src, wait_until='load', timeout=60000)
    pg.wait_for_function('typeof main !== "undefined" && main', timeout=20000)
    pg.add_style_tag(content='.page{max-width:none!important}.stage{overflow:visible!important}')
    pg.wait_for_timeout(1500)
    for tab in ['home', 'insert']:
        for w in [1100, 1280, 1366, 1440, 1485, 1600, 1920]:
            r = pg.evaluate('''([tab,w]) => { main.setMode('full'); main.showTab(tab); main.setWidth(w); const S = main.S;
               return {states:S.states, pct:+(S.used/S.avail*100).toFixed(1)}; }''', [tab, w])
            res[f'{tab}-{w}'] = r
        pg.evaluate('([tab]) => { main.setMode("full"); main.showTab(tab); main.setWidth(1280); }', [tab])
        pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/mockup-writer-{tab}-1280.png')
    # tooltip + backstage shots at 1366
    pg.evaluate('() => { main.setMode("full"); main.showTab("home"); main.setWidth(1366); main.setMode("backstage"); }')
    pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/mockup-writer-backstage-1366.png')
    pg.evaluate('() => main.setMode("full")')
    el = pg.query_selector('#mainHost [data-main] [data-cmd="justify"]')
    el.hover(); pg.wait_for_timeout(900)
    pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/mockup-writer-tooltip-1366.png')
    tip = pg.evaluate('() => { const t = main.root.querySelector(".hw-tip"); const r=t.getBoundingClientRect(), rr=main.root.getBoundingClientRect(); return [t.innerText, Math.round(r.top-rr.top), Math.round(r.width)]; }')
    res['tip'] = tip
    pg.mouse.move(5,5)
    pg.evaluate('() => { main.showTab("insert"); main.setWidth(1366); }')
    # open a folded group popup at narrow width
    pg.evaluate('() => { main.showTab("home"); main.setWidth(1100); }')
    f = pg.query_selector('#mainHost [data-main] .hw-fold')
    if f:
        f.click(); pg.wait_for_timeout(300)
        pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/mockup-writer-folded-popup-1100.png')
    b.close()
print(json.dumps(res, ensure_ascii=False))
