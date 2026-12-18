import zipfile, base64, json, sys
Z='/data/hst-agents/rm102-p3/deb/opt/hst-office1.0/share/config/images_colibre_svg.zip'
z=zipfile.ZipFile(Z); names=set(z.namelist())
links={}
for line in z.read('links.txt').decode().splitlines():
    p=line.split()
    if len(p)==2: links[p[0]]=p[1]
def get(path):
    seen=0
    while path not in names and path in links and seen<10: path=links[path]; seen+=1
    return z.read(path) if path in names else None
def uri(b): return 'data:image/svg+xml;base64,'+base64.b64encode(b).decode()
want=sys.argv[1].split(',')
out={'L':{},'S':{},'LZ':{}}; miss=[]
for n in want:
    l=get(f'cmd/lc_{n}.svg'); s=get(f'cmd/sc_{n}.svg')
    if l is None or s is None: miss.append(n); continue
    out['L'][n]=uri(l); out['S'][n]=uri(s); out['LZ'][n]=24
print(json.dumps(miss),file=sys.stderr)
json.dump(out,open(sys.argv[2],'w'))
