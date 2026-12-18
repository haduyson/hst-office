import os,re,base64
B='/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/'
def links(path):
    m={}
    if os.path.exists(path):
        for l in open(path,encoding='utf8'):
            p=l.split()
            if len(p)==2 and not l.startswith('#'): m[p[0]]=p[1]
    return m
CL=links(B+'ic/links.txt'); HL=links(B+'hc/links.txt')
def find(name,size):
    pre={'L':'lc_','S':'sc_'}[size]
    for cand in ['cmd/%s%s.svg'%(pre,name),'cmd/%s%s.png'%(pre,name)]:
        for _ in range(4):
            if os.path.exists(B+'ic/'+cand.replace('.png','.svg')): return B+'ic/'+cand.replace('.png','.svg')
            if os.path.exists(B+'hc/'+cand): return B+'hc/'+cand
            if cand in CL: cand=CL[cand]; continue
            if cand in HL: cand=HL[cand]; continue
            if cand.replace('.svg','.png') in CL: cand=CL[cand.replace('.svg','.png')]; continue
            if cand.replace('.svg','.png') in HL: cand=HL[cand.replace('.svg','.png')]; continue
            break
    return None
def uri(name,size):
    f=find(name,size)
    if not f: return None
    data=open(f,'rb').read()
    return 'data:image/svg+xml;base64,'+base64.b64encode(data).decode()
