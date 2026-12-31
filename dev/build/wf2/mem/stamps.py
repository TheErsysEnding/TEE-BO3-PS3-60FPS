"""stamps.py rec: the chip's own time stamps of a recorded picture in the order of the stream: every step from its first to its second stamp, and the pieces between the steps"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; L=[]; nd=0; R=0x39d00000
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    r=me&0xffff
    if r==0x1808 and V[0]==0: nd+=1
    if r==0x1800:
        n=(V[0]&0xffffff)>>4; q=n-base-slot*96
        if 0<=q<96: L.append((q,n,nd)); 
t=lambda n: struct.unpack('>Q',m.b(R+16*n,8))[0]
p=None; T0=None; S=0
for q,n,d in L:
    x=t(n)
    if T0 is None: T0=x
    if p is not None:
        dt=(x-p[1])/1e6; S+=dt
        print('%-26s %8.3f ms  draws %5d   at %8.3f'%('step %d'%(q//2) if q%2 and p[0]==q-1 else 'between %d%s and %d%s'%(p[0]//2,'ab'[p[0]%2],q//2,'ab'[q%2]),dt,d-p[2],(x-T0)/1e6))
    p=(q,x,d)
print('sum %.3f'%S)
