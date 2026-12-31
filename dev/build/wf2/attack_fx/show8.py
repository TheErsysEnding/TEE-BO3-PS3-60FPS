"""show8.py: the 8 old templates and the author's new ones as text -> x/old_<name>.txt, x/new_<name>.txt"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fx']
from fxlib import *; import fxgen, fpdis
O='@BO3@/build/wf2/attack_fx/x/'
def show(prog,con):
    pl={p:c for c,d,P in con for p in P}; L=[]
    for l in fpdis.dec(prog,3000)[0]:
        q=int(l[:3],16); L.append(l+('      <- c%d'%pl[q+1] if q+1 in pl else ''))
    return L
T=templates()
for n,t in T.items():
    k=n[:8]; r=fxgen.ROLE.get(k) or fxgen.ROLE.get(n)
    L=show(t.prog,t.con); open(O+'old_%s.txt'%k,'w',encoding='utf8',newline='\n').write('%s regs %d sw %02x head %s con %s roles %s\n'%(n,t.regs,t.sw,t.head.hex(' ',2),[(c,len(P)) for c,d,P in t.con],r)+'\n'.join(L)+'\n')
    if r:
        p,c=fxgen.asm(fxgen.text(k)); M=show(p,[(i,0,P) for i,P in c.items()]); open(O+'new_%s.txt'%k,'w',encoding='utf8',newline='\n').write('\n'.join(M)+'\n'); print(k,len(L),'->',len(M),'instructions, quads',len(t.prog)//16,'->',len(p)//16,'regs',t.regs,'head',t.head.hex(' ',2),r)
print(list(T))
