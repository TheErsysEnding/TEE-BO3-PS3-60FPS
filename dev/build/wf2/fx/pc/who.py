"""who.py: where do the commands of the particle clouds (step 36, 6144 numbers) stand in memory and what is around them"""
import sys; sys.path[:0]=['@BO3@/build/wf2/vp']
from vplib import *
for fr in ('frame1','frame2','frame3'):
    m=Mem().cmd(ROOT+'logs/snap/%s/frame.cmd'%fr); s36=[]
    for d in frame(m,consts=False):
        if d.step==36: s36.append((d.addr,d.n,sum(c for _,c in d.batches),d.kind,d.idxaddr,d.vp,d.prim))
    print(fr,'draws in step 36:',len(s36))
    for i,r in enumerate(s36): print('   %2d addr %08x n %5d idx %5d kind %s index list %08x vp %s prim %s'%((i,)+r[:4]+(r[4] or 0,r[5] if r[5] is None else ('%08x'%r[5] if isinstance(r[5],int) else str(r[5])[:20]),r[6])))
