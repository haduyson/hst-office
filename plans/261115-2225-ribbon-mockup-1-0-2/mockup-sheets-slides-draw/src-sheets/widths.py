import sys, json
from playwright.sync_api import sync_playwright
src = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-sheets-slides-draw.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell')
    pg = b.new_page(viewport={'width': 2100, 'height': 1300})
    pg.goto('file://' + src, wait_until='load'); pg.wait_for_function('typeof main !== "undefined" && main'); pg.wait_for_timeout(1500)
    for spec in sys.argv[1:]:
        app, tab = spec.split(':')
        r = pg.evaluate('''([app,tab]) => { main.setApp(app, tab); const m = main.root.querySelector('.hw-measure'); const out = {};
          for (const g of APPS[app].tabs[tab].groups) { out[g.id] = {}; for (const st of g.ladder) { m.innerHTML = groupHTML(g, st); out[g.id][st] = Math.round(m.firstElementChild.getBoundingClientRect().width); } m.innerHTML=''; }
          return out; }''', [app, tab])
        print(spec, json.dumps(r))
    b.close()
