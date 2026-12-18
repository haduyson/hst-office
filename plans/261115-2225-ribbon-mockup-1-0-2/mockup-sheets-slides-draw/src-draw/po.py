import re,json,sys
T='/data/hst-agents/ribbon-g10-menus/fresh/translations/source/vi/'
def parse(path):
    d={}; cur={}; key=None
    def flush():
        if 'msgid' in cur: d[(cur.get('msgctxt',''),cur['msgid'])]=cur.get('msgstr','')
    for line in open(path,encoding='utf8'):
        line=line.rstrip('\n')
        m=re.match(r'^(msgctxt|msgid|msgstr) "(.*)"$',line)
        if m:
            if m.group(1)=='msgctxt' or (m.group(1)=='msgid' and 'msgid' in cur and key!='msgctxt'):
                flush(); cur={}
            key=m.group(1); cur[key]=json.loads('"'+m.group(2)+'"'); continue
        m=re.match(r'^"(.*)"$',line)
        if m and key: cur[key]+=json.loads('"'+m.group(1)+'"'); continue
        if not line.strip(): flush(); cur={}; key=None
    flush(); return d
ov={}
for l in open('vi-overrides.jsonl',encoding='utf8'):
    l=l.strip()
    if not l or not l.startswith('{'): continue
    o=json.loads(l); ov[(o['file'],o['msgctxt'],o['msgid'])]=o['msgstr']
UI=parse(T+'officecfg/registry/data/org/openoffice/Office/UI.po')
SD=parse(T+'sd/messages.po')
def ui(cmd,field='Label'):
    res={}
    for (c,i),s in UI.items():
        parts=c.split('\n')
        if len(parts)>=3 and parts[1].endswith('.'+cmd) and parts[2]==field:
            k=('officecfg/registry/data/org/openoffice/Office/UI.po',c,i)
            res[parts[0]]=(i,ov.get(k,s))
    return res
def sd(ctx,msgid):
    for f in ['sd/messages.po']:
        k=(f,ctx,msgid)
        if k in ov: return ov[k]
    return SD.get((ctx,msgid),'')
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a.startswith('.uno:'):
            print(a, {f:ui(a,f) for f in ['Label','ContextLabel','TooltipLabel']})
        else:
            c,i=a.split('=',1); print(a,'->',repr(sd(c,i)))
