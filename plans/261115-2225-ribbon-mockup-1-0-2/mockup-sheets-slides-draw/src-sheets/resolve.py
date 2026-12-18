import os, json, subprocess
B='/data/hst-upstream/libreoffice/icon-themes/colibre_svg/'
links={}
for l in open('/data/hst-upstream/libreoffice/icon-themes/colibre/links.txt'):
    p=l.split()
    if len(p)==2: links[p[0].replace('.png','.svg')]=p[1].replace('.png','.svg')
hst={}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hstglyphs.txt')):
    l=l.strip(); n=os.path.basename(l)[:-4]; hst.setdefault(n,l)
def res(path):
    for _ in range(6):
        if os.path.exists(B+path): return ('c',B+path)
        if path in links: path=links[path]; continue
        return None
def find(name, size):
    pre='lc_' if size=='L' else 'sc_'
    if name.startswith('tr-'): return res('sd/cmd/transition-'+name[3:]+'.svg')
    if name.startswith('lay-'): return res('sd/res/layout_'+name[4:]+'.svg')
    if name.startswith('res-'): return res('sd/res/'+name[4:]+'.svg')
    r=res('cmd/'+pre+name+'.svg')
    if r: return r
    if name in hst: return ('h',hst[name])
    return None
if __name__=='__main__':
    d=json.load(open('need.json'))
    for i in d['icons']:
        if i.startswith('an-'): continue
        a=find(i,'L'); b=find(i,'S')
        if not a or not b or a[0]=='h': print(i, a and a[0], b and b[0], a[1] if a and a[0]=='h' else '')
