"""twin2.py rec: words of the shadow lists of two successive pictures compared (jumps between the pieces left out)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
m=M(sys.argv[1])
def words(b):
    O=[]; a=b+0x80
    for n in range(300000):
        w=m.u(a)
        if w&0xe0000003==0x20000000:
            t=m.base+(w&0x1ffffffc)
            if t in (b+0x10,b+0x14) or t==a: return O
            a=t; continue
        O.append((a,w)); a+=4
        if w&3==0:
            for i in range(w>>18&0x7ff): O.append((a,m.u(a))); a+=4
    return O
H=[b for b in range(0x38000000,0x39300000,0x100) if (m.u(b)>>29==1 and (m.u(b)&3)==0 and (m.u(b)&0x1ffffffc)-(b-0x30000000)==0x80 and m.u(b+16)==0x1002)]
P={}
for b in H: P.setdefault(m.u(b+12),[]).append(b)
print({hex(k):['%x'%x for x in v] for k,v in P.items()})
A,B=sorted(P); B,A=B,A
for x,y in list(zip(P[A],P[B]))[:18]:
    p,q=words(x),words(y); d=[(i,u,v) for i,(u,v) in enumerate(zip(p,q)) if u[1]!=v[1]]; print('%x / %x: words %d / %d, different %d %s'%(x,y,len(p),len(q),len(d) if len(p)==len(q) else -1,[(i,'%x'%u[1],'%x'%v[1]) for i,u,v in d[:6]]))
