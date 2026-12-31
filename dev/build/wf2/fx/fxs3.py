"""fxs3.py: where do the index addresses / element pointers of the sprite lists appear in the snapshot"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/fpload'); from snapmem import Snap; import struct, numpy as np
S=Snap('fire'); B=0x16ac790; n=S.u32(B+0x4cd00); E=[tuple(int(x) for x in S.words(B+0x4100+16*k,4)) for k in range(n)]
W=[]
for a,l,m,o in S.R: W.append((a,np.frombuffer(m[o:o+l//4*4],'>u4') if o%4==0 else None))
def find(v,lim=12):
    r=[]
    for a,w in W:
        for i in np.nonzero(w==v)[0][:lim]: r.append(a+4*int(i))
    return r
for k in (0,2,5,11,24):
    e=E[k]; print(k,'%x %x %x %x'%e); 
    for v in e[:2]: print('   %x:'%v,['%x'%x for x in find(v)])
