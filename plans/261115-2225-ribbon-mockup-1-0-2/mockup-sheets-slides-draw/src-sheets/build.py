import json, os, re, base64, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from resolve import find
SP = os.path.dirname(os.path.abspath(__file__))
SRC = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/spec-mockup.html'
OUT = '/home/office/plans/261115-2225-ribbon-mockup-1-0-2/mockup-sheets-slides-draw/hinh-mau-sheets.html'
lines = open(SRC, encoding='utf8').read().split('\n')
head = lines[0]                                   # same frame line as the source file
css = '\n'.join(lines[4:266])                     # <style> ... last rule (line 5..266)
assert css.startswith('<style>')
icons_line = lines[334]; banners_line = lines[335]
assert icons_line.startswith('const ICONS') and banners_line.startswith('const BANNERS')
WI = json.loads(icons_line[len('const ICONS = '):].rstrip().rstrip(';'))
git = lambda p: subprocess.run(['git', '-C', '/home/office', 'show', 'origin/rc/1.0.2-batch5:' + p], capture_output=True, text=True).stdout
need = json.loads(subprocess.run(['node', os.path.join(SP, 'listicons.js')], capture_output=True, text=True, cwd=SP).stdout)['icons']
ALIAS = {'accessibilitycheck': 'sidebardeck.a11ycheckdeck', 'checkforupdates': 'updatecurindex', 'createnames': 'definename', 'insertname': 'name',
         'datafilterremovefilter': 'removefiltersort', 'editlinks': 'pasteaslink', 'editvba': 'basicideappear', 'formatpercent': 'numberformatpercent',
         'hstconverttexttonumber': 'numberformatstandard', 'leftpanedraw': 'leftpaneimpress', 'setupusbtoken': 'signature', 'showsolutions': 'browseview'}
def data_uri(kind, path):
    raw = open(path, 'rb').read() if kind == 'c' else git(path).encode()
    return 'data:image/svg+xml;base64,' + base64.b64encode(raw).decode()
ICONS = {'L': {}, 'S': {}}; report = []
extra = ['recsearch', 'sidebar', 'saveas', 'exportdirecttopdf', 'signature', 'closedoc', 'optionstreedialog', 'transformdialog', 'xlinecolor', 'basicshapes', 'fontworkgalleryfloater', 'insertgraphic', 'gallery']
for name in sorted(set(need) | set(extra)):
    for size in ('L', 'S'):
        if name in WI[size]: ICONS[size][name] = WI[size][name]; continue   # same glyph as the approved Writer mock-up
        r = find(ALIAS.get(name, name), size)
        if r: ICONS[size][name] = data_uri(*r)
        else: report.append(name + ':' + size)
print('icons without image:', report, file=sys.stderr)
# descriptions and shortcuts from the product data
td = json.loads(git('data/ribbon/tooltip-descriptions.json'))
DESC = {k: v['vi'] for k, v in td['descriptions'].items() if v.get('vi')}
sc = json.loads(git('data/ribbon/shortcuts-office-parity.json'))
SHORT = {}
for r in sc['rows']:
    if r['status'] not in ('match', 'changed'): continue          # only keys that equal the familiar suite's key in HST
    m = SHORT.setdefault(r['app'], {})
    u0 = r['uno'][0]
    if u0 not in m: m[u0] = r['office']
for r in sc['rows']:                                                # secondary commands of a row, if not already bound
    if r['status'] not in ('match', 'changed'): continue
    for u in r['uno'][1:]:
        SHORT[r['app']].setdefault(u, r['office'])
body = open(os.path.join(SP, 'page-body-sheets.html'), encoding='utf8').read()
body = body.replace('/*@NOTES@*/', open(os.path.join(SP, 'notes.html'), encoding='utf8').read())
body = body.replace('/*@BEFORE_AFTER@*/', open(os.path.join(SP, 'before-after.html'), encoding='utf8').read().split('<figure><figcaption><b>HST Slides')[0])
title = '<title>Thanh công cụ HST Sheets</title>'
css = css.rstrip()
assert css.endswith('</style>') is False
out = '\n'.join([head, title, lines[2], lines[3], css, open(os.path.join(SP, 'extra.css')).read(), '</style>', body, '<script>', '"use strict";',
  'const ICONS = ' + json.dumps(ICONS, separators=(',', ':')) + ';', banners_line,
  'const DESC = ' + json.dumps(DESC, ensure_ascii=False, separators=(',', ':')) + ';',
  'const SHORTCUTS = ' + json.dumps(SHORT, ensure_ascii=False, separators=(',', ':')) + ';',
  open(os.path.join(SP, 'data.js'), encoding='utf8').read(), "Object.keys(APPS).forEach(k => { if (k !== 'sheets') delete APPS[k]; });", open(os.path.join(SP, 'engine.js'), encoding='utf8').read(),
  '</script>', '', '</body></html>'])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf8').write(out)
print('written', OUT, os.path.getsize(OUT))
