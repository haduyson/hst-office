import json,re,xml.etree.ElementTree as ET
from po import ui,sd
r=ET.parse('/data/hst-agents/ribbon-g10-menus/fresh/sd/uiconfig/sdraw/ui/notebookbar.ui').getroot()
TD=json.load(open('tooltip-descriptions.json')); KT=json.load(open('keytips-office-parity.json'))['commands']['sdraw']
SC=[x for x in json.load(open('shortcuts-office-parity.json'))['rows'] if x['app']=='draw']
def props(o): return {p.get('name'):(p.text or '') for p in o.findall('property')}
def ctxof(o,name):
    for p in o.findall('property'):
        if p.get('name')==name: return p.get('context'),p.text
    return None,None
def label(cmd,o=None):
    if o is not None:
        c,t=ctxof(o,'hst-ribbon-label')
        if t: return sd(c,t) or t
    base=cmd.split('?')[0]
    for f in ['ContextLabel','Label']:
        v=ui(base,f)
        for mod in ['DrawImpressCommands.xcu','GenericCommands.xcu']:
            if mod in v: return (v[mod][1] or v[mod][0]).replace('~','')
        if v: x=list(v.values())[0]; return (x[1] or x[0]).replace('~','')
    return ''
def desc(cmd,o=None):
    if o is not None:
        c,t=ctxof(o,'hst-ribbon-description')
        if t: return sd(c,t) or t
    b=cmd.split('?')[0]
    ad=TD['app_descriptions'].get('draw',{}).get(b) if isinstance(TD['app_descriptions'].get('draw'),dict) else None
    d=ad or TD['descriptions'].get(b)
    return d['vi'] if d else ''
def short(cmd):
    b=cmd.split('?')[0].replace('.uno:','')
    for x in SC:
        if b in x['uno'] and x['status']!='deviation': return x['office']
    return ''
out={}
for o in r.iter('object'):
    p=props(o); a=p.get('action-name')
    if a and o.get('id') not in out:
        out[o.get('id')]=dict(cmd=a,vi=label(a,o),d=desc(a,o),k=short(a))
for m in r.iter('object'):
    if m.get('class') in ('GtkMenuItem','GtkCheckMenuItem'):
        p=props(m); a=p.get('action-name')
        if a: out['menu:'+a]=dict(cmd=a,vi=label(a),d=desc(a),k=short(a))
json.dump(out,open('cmds.json','w'),ensure_ascii=False,indent=0)
for k,v in out.items(): print(k,'|',v['cmd'],'|',v['vi'],'|',v['k'],'|',v['d'][:70])
