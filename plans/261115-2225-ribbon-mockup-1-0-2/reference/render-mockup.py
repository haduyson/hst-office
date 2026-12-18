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
        for w in [1366, 1485, 1920]:
            r = pg.evaluate('''([tab,w]) => { main.setMode('full'); main.showTab(tab); main.setWidth(w);
               const S = main.S; const grs = [...main.root.querySelectorAll('[data-main] .hw-grp')].map(g => ({id:g.dataset.g, st:g.dataset.state, w:Math.round(g.getBoundingClientRect().width)}));
               const bn = main.root.querySelector('.hw-banner').getBoundingClientRect(); const rr = main.root.getBoundingClientRect();
               return {states:S.states, used:Math.round(S.used), avail:Math.round(S.avail), pct: +(S.used/S.avail*100).toFixed(1), groups:grs, banner:[Math.round(bn.width), Math.round(bn.height), Math.round(bn.top-rr.top)]}; }''', [tab, w])
            res[f'{tab}-{w}'] = r
            el = pg.query_selector('#mainHost .hw')
            el.screenshot(path=f'{out}/mockup-writer-{tab}-{w}.png')
    for w in [1366, 1920]:
        pg.evaluate('([w]) => { main.setMode("full"); main.showTab("home"); main.setWidth(w); main.toggleCollapse(); }', [w])
        pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/mockup-writer-collapsed-{w}.png')
        r = pg.evaluate('() => { const bn = main.root.querySelector(".hw-banner").getBoundingClientRect(); const rr = main.root.getBoundingClientRect(); return [Math.round(bn.width), Math.round(bn.height), Math.round(bn.top-rr.top)]; }')
        res[f'collapsed-{w}'] = r
        pg.evaluate('() => { main.setOverlay(true); }')
        pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/mockup-writer-overlay-{w}.png')
        pg.evaluate('() => { main.setMode("full"); }')
    res['widths'] = pg.evaluate('() => main.widths()')
    res['fonts'] = pg.evaluate('() => [...document.fonts].filter(f=>f.status==="loaded").map(f=>f.family+" "+f.weight)')
    b.close()
print(json.dumps(res, ensure_ascii=False, indent=1))
