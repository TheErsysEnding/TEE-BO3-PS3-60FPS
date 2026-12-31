"""stackf.py: deepest possible stack of the common filter and of the driver lit.bin, from the machine code (frames, call graph); and the stack pointer of the game at the place of the hook"""
import re,sys
def funcs(p):
    F={}; cur=None
    for l in open(p,encoding='utf8',errors='replace'):
        m=re.match(r'^([0-9a-f]{8}) <([^>]+)>:',l)
        if m: cur=m[2]; F[cur]={'fr':0,'call':set(),'ind':0,'a':int(m[1],16)}; il={}; continue
        m=re.match(r'^\s+([0-9a-f]+):\s+(?:[0-9a-f]{2} ){4}\s*(\S+)\s*(.*)$',l)
        if not m or cur is None: continue
        o,a=m[2],m[3]
        r=re.match(r'\$(\d+),(-?\d+)',a)
        if o in('il','ila') and r: il[int(r[1])]=int(r[2])
        r=re.match(r'\$1,\$1,(-?\d+)',a)
        if o=='ai' and r and int(r[1])<0: F[cur]['fr']=max(F[cur]['fr'],-int(r[1]))
        r=re.match(r'\$1,\$1,\$(\d+)',a)
        if o=='a' and r and il.get(int(r[1]),0)<0: F[cur]['fr']=max(F[cur]['fr'],-il[int(r[1])])
        if o in('brsl','brasl','br','bra') or o.startswith('br'):
            t=re.search(r'<([^>+]+)(\+0x[0-9a-f]+)?>',a)
            if t and t[1]!=cur and not t[2]: F[cur]['call'].add(t[1])
        if o in('bisl','bisled') : F[cur]['ind']+=1
    return F
def deep(F,f,path=()):
    if f in path: return (10**9,('RECURSION',f))
    if f not in F: return (0,('outside:'+f,))
    b=(0,())
    for c in F[f]['call']:
        d=deep(F,c,path+(f,))
        if d[0]>b[0]: b=d
    return (F[f]['fr']+b[0],(f,)+b[1])
F=funcs('filt/filt.txt'); print({k:v['fr'] for k,v in F.items()}); print('indirect calls',{k:v['ind'] for k,v in F.items() if v['ind']})
for e in ('go','walk','run','swap','add'):
    d,p=deep(F,e); print(e,d,hex(d),' > '.join(p))
