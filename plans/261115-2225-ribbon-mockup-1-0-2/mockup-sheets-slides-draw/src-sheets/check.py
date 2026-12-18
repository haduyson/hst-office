import json, sys
from playwright.sync_api import sync_playwright
src = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-sheets.html'
out = sys.argv[1]; shots = len(sys.argv) > 2
res = {}; errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell')
    pg = b.new_page(viewport={'width': 2100, 'height': 1300})
    pg.on('console', lambda m: m.type in ('error', 'warning') and errs.append(m.text))
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + src, wait_until='load', timeout=60000)
    pg.wait_for_function('typeof main !== "undefined" && main', timeout=20000)
    pg.add_style_tag(content='.page{max-width:none!important}.stage{overflow:visible!important}')
    pg.wait_for_timeout(1500)
    for app, tabs in pg.evaluate('() => Object.fromEntries(Object.entries(APPS).map(([k,a]) => [k, a.row.map(r=>r[0])]))').items():
        for tab in tabs:
            for w in [1366, 1485, 1920]:
                r = pg.evaluate('''([app,tab,w]) => { main.setMode('full'); if (main.S.app!==app) main.setApp(app); main.showTab(tab); main.setWidth(w);
                   const S = main.S; const over = [...main.root.querySelectorAll('[data-main] .hw-grp')].some(g => g.getBoundingClientRect().right > main.root.querySelector('.hw-banner').getBoundingClientRect().left - 8);
                   return {st: Object.values(S.states).join(''), pct: +(S.used/S.avail*100).toFixed(1), over}; }''', [app, tab, w])
                res[f'{app}-{tab}-{w}'] = r
                if shots and tab in ('home', 'insert'):
                    pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/{app}-{tab}-{w}.png')
    b.close()
for k, v in res.items(): print(k, v)
print('ERRORS', errs)
