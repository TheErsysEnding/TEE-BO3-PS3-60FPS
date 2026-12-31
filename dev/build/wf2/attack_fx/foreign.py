"""foreign.py: the material with the constant 'desaturation' whose programs are not all effect_simple"""
import sys; sys.dont_write_bytecode=True
from lib import *; import fxmat0
S=snap(); u=S.u32; M={r[0] for r in fxmat0.rows()}; e=[int(v) for v in S.words(0x14f2780+24*6,6)]; fr=set(); q=e[5]
while q: fr.add(q); q=u(q)
used,two=pickle.load(open('x/marks_r20c.pkl','rb'))
for i in range(e[2]):
    m=e[0]+0x28*i
    if m in fr or m in M or not u(m+32): continue
    n=u(m+20)>>4&63; c=u(m+32)
    if not any(u(c+32*k)==0x5daffd11 for k in range(n)): continue
    ts=u(m+24); print(hex(m),S.cs(u(m),80),'technique set',hex(ts),S.cs(u(ts),80),'used by an effect',m in used)
    for i in range(37):
        t=u(ts+12+4*i)
        if t:
            for p in range(u(t+4)&0xffff):
                a=t+8+40*p; na=sum(S.rd(a+12,3)); ar=u(a+36); fp=u(a+8); print('  type',i,'pass',p,'program',S.cs(u(fp),60),'vertex',S.cs(u(u(a+4)),60) if u(a+4) else None,'arguments that read the constant',[S.rd(ar+8*k,8).hex() for k in range(sum(S.rd(a+12,4))) if u(ar+8*k+4)==0x5daffd11])
    print('  states',['%08x'%int(x) for x in S.words(u(m+36),2*(u(m+20)>>10&15))]); print('  constants',[S.rd(c+32*k,16).hex() for k in range(n)])
