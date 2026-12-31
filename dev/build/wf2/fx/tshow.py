"""tshow.py name-part ...: templates with the patched numbers marked"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fpload']
from dump import *; import fpdis
S=Snap('r20c'); L=assets(S)
if A[0]=='list':
    for x in L:
        if any(a in x['name'] for a in A[1:]):
            t=load(S,x)
            if t: O,K,R=fpdis.dec(t.prog,3000); print('%-50s %3d inst %3d quads regs %d sw %02x inputs %04x con %s'%(x['name'],len(O),len(t.prog)//16,t.regs,t.sw,t.mask if hasattr(t,'mask') else 0,[(c,len(P)) for c,d,P in t.con]))
    sys.exit()
for x in L:
    if any(a in x['name'] for a in A):
        t=load(S,x); pl={p:c for c,d,P in t.con for p in P}; O,K,R=fpdis.dec(t.prog,3000); print('==',x['name'],len(O),'regs',t.regs,'sw %02x'%t.sw,t.con, 'vars', {k:(v if not isinstance(v,(bytes,bytearray,list)) else '..') for k,v in vars(t).items()})
        for l in O: q=int(l[:3],16); print(l+('      <- c%d'%pl[q+1] if q+1 in pl else ''))
