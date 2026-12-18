"""Build hinh-mau-slides.html from the approved Writer mockup (CSS, icons, banners, engine pattern) and the Slides data."""
import base64, io, json, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))   # the sources in this folder are the reference copy
sys.path.insert(0, HERE)
from data_slides import CMD, LAYOUT_TILES, QAT, TABS, TAB_ROW, REF, LAUNCH_REF
from PIL import Image

GEN = '/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/gen'   # icons-new.json (Colibre icons extracted once)
D = '/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/d'
SPEC = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/spec-mockup.html'
OUT = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-slides.html'

lines = open(SPEC, encoding='utf-8').read().split('\n')
head1 = lines[0]
css = '\n'.join(lines[4:267])           # <style> ... </style>
icons_w = json.loads(lines[334][len('const ICONS = '):].rstrip(';'))
banners_line = lines[335]

# icons: the Writer mockup's set first (same look), Colibre SVG of the installed build for Slides-only commands
icons_n = json.load(open(GEN + '/icons-new.json'))
for k in ('L', 'S', 'LZ'):
    for name, v in icons_n[k].items():
        icons_w[k].setdefault(name, v)
need = {c['i'] for c in CMD.values() if 'i' in c} | {'recsearch', 'saveas', 'exportdirecttopdf', 'signature', 'closedoc', 'optionstreedialog'}
missing = sorted(n for n in need if n not in icons_w['L'])
print('missing icons:', missing)
icons_w = {k: {n: v for n, v in icons_w[k].items() if n in need} for k in icons_w}

# Descriptions: the Slides .ui line (hst-ribbon-description, ribbon_ux_impress_draw_data.DESCRIPTIONS) first, then
# data/ribbon/tooltip-descriptions.json (impress override, then every app); the mockup's own sentence only when both lack one
ns = {}; exec(open(D + '/impress_data.py', encoding='utf-8').read(), ns)
td = json.load(open(D + '/tooltip-descriptions.json'))
src_count = {'ui': 0, 'json': 0, 'own': 0}
for c in CMD.values():
    u = c.get('u')
    if not u or c.get('kd'):   # kd: the mock-up's own sentence describes a menu button better than the single command's
        continue
    key = u if ':' in u else '.uno:' + u
    if key in ns['DESCRIPTIONS']:
        c['d'] = ns['DESCRIPTIONS'][key][1]; src_count['ui'] += 1
    elif key in td['app_descriptions'].get('impress', {}):
        c['d'] = td['app_descriptions']['impress'][key]['vi']; src_count['json'] += 1
    elif key in td['descriptions']:
        c['d'] = td['descriptions'][key]['vi']; src_count['json'] += 1
    else:
        src_count['own'] += 1; print('own description:', key)
print('descriptions:', src_count)

# KeyTips: tab letters from keytips-office-parity.json (they equal the reference); command, group and launcher letters
# straight from the reference capture office-keytips-reference.json (apps.powerpoint.controls), looked up by the
# reference control name in REF / LAUNCH_REF. Nothing is typed by hand.
kt = json.load(open(D + '/keytips-office-parity.json'))
ref = json.load(open(D + '/office-keytips-reference.json'))['apps']['powerpoint']
KEYTIPS = {'tabs': {'impress': kt['tabs']['impress']}}
REF_KT = {}
for tab, ctl in ref['controls'].items():
    m = {}
    for name, letter, _tip in ctl:
        m.setdefault(name, letter)
    REF_KT[tab] = m
used = {}
for tid, names in REF.items():
    tref = TABS[tid]['ref']
    for cid, name in names.items():
        assert name in REF_KT[tref], (tid, cid, name)
        used.setdefault(tref, {})[name] = REF_KT[tref][name]
REF_KT_USED = used
LAUNCH_KT = {k: REF_KT['Home'][v] for k, v in LAUNCH_REF.items()}
# group KeyTips: check every 'gk' against the reference group list
ref_groups = {t: {g[1] for g in v} for t, v in ref['groups'].items()}
for tid, t in TABS.items():
    for g in t['groups']:
        assert g.get('gk') in ref_groups[t['ref']] or g.get('gk') == REF_KT[t['ref']].get('Layout'), (tid, g['id'], g.get('gk'))

# Shortcuts: every row of shortcuts-office-parity.json for the presentation app is the reference suite's key for that
# action, so all of them are shown (match, changed and deviation alike). A row's first UNO command wins.
rows = [r for r in json.load(open(D + '/shortcuts-office-parity.json'))['rows'] if r['app'] == 'impress']
SHORTCUTS = {}
from other_tabs import TABS as OTHER_TABS
other_unos = [it[1] for t in OTHER_TABS for g in t[4] for it in g[2] if it[1]]
for u in [c.get('u') for c in CMD.values()] + other_unos:
    if not u:
        continue
    prim = [r['office'] for r in rows if r['uno'][0] == u]
    if not prim:
        prim = [r['office'] for r in rows if u in r['uno']]
    if prim:
        SHORTCUTS[u] = list(dict.fromkeys(prim))
# Pasting the copied format is the second half of the same reference pair (Ctrl+Shift+C / Ctrl+Shift+V)
if SHORTCUTS.get('FormatPaintbrush') == ['Ctrl+Shift+C', 'Ctrl+Shift+V']:
    SHORTCUTS['FormatPaintbrush'] = ['Ctrl+Shift+C chép định dạng, Ctrl+Shift+V dán định dạng']
DEVIATION = sorted({r['office'] for r in rows if r['status'] == 'deviation'})
print('launchers:', LAUNCH_KT)
print('shortcuts:', SHORTCUTS)
print('deviation rows (reference key shown, product binding differs today):', DEVIATION)

# "before": the real 1.0.2 build at 1366 px (Trang đầu), cropped to the tab row and the toolbar
im = Image.open('/data/hst-agents/ribbon-g10-menus/homefit035/home-fit-impress-1366.png').convert('RGB').crop((0, 0, 1366, 170))
buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
before = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

data_js = '\n'.join([
    'const CMD = ' + json.dumps(CMD, ensure_ascii=False) + ';',
    'const TABS = ' + json.dumps(TABS, ensure_ascii=False) + ';',
    'const TAB_ROW = ' + json.dumps(TAB_ROW, ensure_ascii=False) + ';',
    'const QAT = ' + json.dumps(QAT) + ';',
    'const LAYOUT_TILES = ' + json.dumps(LAYOUT_TILES, ensure_ascii=False) + ';',
    '/* tab letters: keytips-office-parity.json (impress) */',
    'const KEYTIPS = ' + json.dumps(KEYTIPS, ensure_ascii=False) + ';',
    '/* command -> reference control name, and the reference letters (office-keytips-reference.json, presentation app) */',
    'const REF = ' + json.dumps(REF, ensure_ascii=False) + ';',
    'const REF_KT = ' + json.dumps(REF_KT_USED, ensure_ascii=False) + ';',
    '/* shortcuts-office-parity.json (presentation rows, every status) by UNO command */',
    'const SHORTCUTS = ' + json.dumps(SHORTCUTS, ensure_ascii=False) + ';',
    '/* group launchers: reference Font..., Paragraph..., Format Object... */',
    'const LAUNCH_KT = ' + json.dumps(LAUNCH_KT) + ';',
])

extra_css = open(HERE + '/extra.css', encoding='utf-8').read()
body = open(HERE + '/body.html', encoding='utf-8').read()
from other_tabs import other_tabs_html
body = body.replace('{{BEFORE}}', before).replace('{{OTHER_TABS}}', other_tabs_html(KEYTIPS, REF_KT, SHORTCUTS))
engine = open(HERE + '/engine.js', encoding='utf-8').read()

html = '\n'.join([
    head1,
    '<title>Thanh công cụ HST Slides</title>',
    lines[2], lines[3],
    css.replace('</style>', extra_css + '\n</style>'),
    body,
    '<script>', '"use strict";',
    'const ICONS = ' + json.dumps(icons_w) + ';',
    banners_line,
    data_js,
    engine,
    '</script>', '',
])
open(OUT, 'w', encoding='utf-8').write(html)
print('written', OUT, len(html.encode()) / 1e6, 'MB')
