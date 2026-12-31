"""diffm.py: materials whose marks differ between the author's rule and the corrected rule, and the one with a foreign program"""
import sys; sys.dont_write_bytecode=True
from lib import *; import fxmat0
S=snap(); u=S.u32; used,two=pickle.load(open('x/marks_r20c.pkl','rb')); M={r[0]:r for r in fxmat0.rows()}
def pool(t): 
    e=[int(v) for v in S.words(0x14f2780+24*t,6)]; f=set(); q=e[5]
    while q: f.add(q); q=u(q)
    return e,f
use=collections.defaultdict(list)
for t in (28,60,102,103):
    e,f=pool(t)
    for i in range(e[2]):
        a=e[0]+e[1]*i
        if a in f: continue
        for j,v in enumerate(S.words(a,e[1]//4)): 
            if int(v) in M: use[int(v)].append('pool %d item %d %s +%x'%(t,i,S.cs(u(a),50),4*j))
e,f=pool(39)
for i in range(e[2]):
    a=e[0]+0x50*i
    if a in f or not u(a+0x1c): continue
    for k in range(sum(struct.unpack('>4H',S.rd(a+8,8)))):
        q=S.rd(u(a+0x1c)+0x21c*k,0x21c); v=struct.unpack_from('>I',q,0xe0)[0]
        if q[0xc8]==13:
            for x in S.words(v,4*q[0xc9]) if v else []:
                if int(x) in M: use[int(x)].append('decal of '+S.cs(u(a),60))
        elif q[0xc8]>6:
            for x in ([v] if q[0xc9]==1 else [u(v+64*j) for j in range(q[0xc9])] if v else []):
                if x in M: use[x].append('kind %d of %s'%(q[0xc8],S.cs(u(a),60)))
for m,r in M.items():
    z=m in used and m not in two
    if m in use: print('%x'%m,r[1],'author z',int(z),use[m][:4],len(use[m]))
    ts=u(m+24); names=set()
    for i in range(37):
        t=u(ts+12+4*i)
        if t:
            for p in range(u(t+4)&0xffff): names.add(S.cs(u(u(t+8+40*p+8)),60))
    if any(not n.startswith('effect_simple.hlsl#') for n in names): print('FOREIGN %x'%m,r[1],'technique set',S.cs(u(ts),80),names,'states',['%08x'%int(x) for x in S.words(u(m+36),2*(u(m+20)>>10&15))],'constants',[(S.rd(u(m+32)+32*k,16)[4:16],struct.unpack('>4f',S.rd(u(m+32)+32*k+16,16))) for k in range(u(m+20)>>4&63)][:3], 'z',int(z),'used',m in used)
