import sys, json
from playwright.sync_api import sync_playwright
EXE='/root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell'
URL='file:///home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-slides.html'
OUT='/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/shots/'
import os; os.makedirs(OUT, exist_ok=True)
cases = sys.argv[1:] or ['w=1366','w=1485','w=1920','w=1366&tab=insert','w=1485&tab=insert','w=1920&tab=insert','w=1366&mode=collapsed','w=1366&kt=1','w=1366&tab=insert&kt=1','w=1366&theme=dark','w=1366&mode=overlay']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    for q in cases:
        pg = b.new_page(viewport={'width': 1990, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        pg.goto(URL + '?' + q); pg.wait_for_timeout(3200)
        pg.add_style_tag(content='.page{max-width:none!important}.stage{overflow:visible!important}')
        pg.wait_for_timeout(200)
        info = pg.evaluate('''() => { const m = window.__mock; const r = m.root; const S = m.S;
          const over = [...r.querySelectorAll('.hw-groups[data-main] .hw-grp')].filter(g => g.getBoundingClientRect().right > r.querySelector('.hw-banner').getBoundingClientRect().left).length;
          return {W:S.W, tab:S.tab, states:S.states, used:Math.round(S.used), avail:Math.round(S.avail), pct:+(S.used/S.avail*100).toFixed(1), overlapBanner:over,
                  docOverflow: document.documentElement.scrollWidth > innerWidth}; }''')
        print(q, json.dumps(info, ensure_ascii=False), 'ERR' if errs else '', errs[:3])
        el = pg.query_selector('#mainHost .hw')
        el.screenshot(path=OUT + q.replace('&','_').replace('=','-') + '.png')
        pg.close()
    b.close()
