"""fcall.py addr [depth]: function that contains addr, who calls it (code of the snapshot 'fire')"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']
from snapmem import Snap; import numpy as np
S=Snap('fire'); B=0x10000; w=np.array(S.words(B,0xc00000//4)).astype(np.int64); op=w>>26; li=((w&0x3fffffc)^0x2000000)-0x2000000; T=np.where(op==18,np.where(w&2,li,B+4*np.arange(len(w))+li),-1); targets=set(T[(op==18)&(w&1==1)].tolist())
def start(a):
    while a not in targets and a>B: a-=4
    return a
def callers(t): return [B+4*int(i) for i in np.nonzero(T==t)[0]]
def show(a,d,ind=0,seen=set()):
    s=start(a); c=callers(s); print(' '*ind+'%x (function %x) called from %s'%(a,s,' '.join('%x'%x for x in c[:24])))
    if d and s not in seen:
        seen.add(s)
        for x in c[:12]: show(x,d-1,ind+3)
if __name__=='__main__': show(int(A[0],16),int(A[1]) if len(A)>1 else 1)
