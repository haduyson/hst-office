import json, sys
from playwright.sync_api import sync_playwright
src = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-draw.html'; out = sys.argv[1]
tabs = sys.argv[2].split(',') if len(sys.argv) > 2 else ['home','insert','arrange','page','pdf','review','view','help','ext']
res = {}; errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell')
    pg = b.new_page(viewport={'width': 2100, 'height': 1200})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto('file://' + src, wait_until='load', timeout=60000)
    pg.wait_for_function('typeof main !== "undefined" && main', timeout=20000)
    pg.add_style_tag(content='.page{max-width:none!important}.stage{overflow:visible!important}')
    pg.wait_for_timeout(1500)
    for tab in tabs:
        for w in [1366, 1485, 1920]:
            r = pg.evaluate('''([tab,w]) => { main.setMode('full'); main.showTab(tab); main.setWidth(w);
               const S = main.S; const grs = [...main.root.querySelectorAll('[data-main] .hw-grp')];
               const last = grs[grs.length-1].getBoundingClientRect(); const bn = main.root.querySelector('.hw-banner').getBoundingClientRect(); const rr = main.root.getBoundingClientRect();
               // overflow check: any button wider than its box / any group past banner zone
               const over = [...main.root.querySelectorAll('[data-main] .hw-lb .lbl, [data-main] .hw-sb span')].filter(e => e.scrollWidth > e.clientWidth + 1).length;
               return {st: Object.entries(S.states).map(([k,v])=>k+':'+v).join(' '), pct: +(S.used/S.avail*100).toFixed(1), lastRight: Math.round(last.right-rr.left), bannerLeft: Math.round(bn.left-rr.left), banner:[Math.round(bn.width),Math.round(bn.height)], over}; }''', [tab, w])
            res[f'{tab}-{w}'] = r
            if tab in ('home','insert','arrange') or w == 1366:
                pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/draw-{tab}-{w}.png')
    for w in [1366, 1920]:
        pg.evaluate('([w]) => { main.setMode("full"); main.showTab("home"); main.setWidth(w); main.toggleCollapse(); }', [w])
        pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/draw-collapsed-{w}.png')
        res[f'collapsed-{w}'] = pg.evaluate('() => { const bn = main.root.querySelector(".hw-banner").getBoundingClientRect(); const q = main.root.querySelector(".hw-quick").getBoundingClientRect(); return [Math.round(bn.width), Math.round(bn.height), Math.round(q.height)]; }')
        pg.evaluate('() => { main.setOverlay(true); }')
        pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/draw-overlay-{w}.png')
        pg.evaluate('() => { main.setMode("full"); }')
    pg.evaluate('() => { main.showTab("home"); main.setWidth(1366); document.getElementById("ktChk").click(); }')
    pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/draw-keytips-1366.png')
    pg.evaluate('() => { document.getElementById("ktChk").click(); main.setMode("backstage"); }')
    pg.query_selector('#mainHost .hw').screenshot(path=f'{out}/draw-backstage-1366.png')
    pg.evaluate('() => { main.setMode("full"); }')
    pg.set_viewport_size({'width': 1366, 'height': 900})
    pg.wait_for_timeout(300)
    pg.screenshot(path=f'{out}/page-1366-full.png', full_page=True)
    pg.evaluate('() => document.documentElement.setAttribute("data-theme","dark")')
    pg.screenshot(path=f'{out}/page-1366-dark.png', full_page=False)
    res['docOverflowX'] = pg.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
    res['rule'] = pg.evaluate('() => document.getElementById("ruleCheck").textContent')
    b.close()
res['errors'] = errs
print(json.dumps(res, ensure_ascii=False, indent=0))
