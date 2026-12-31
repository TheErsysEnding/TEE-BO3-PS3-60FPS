"""still.py: which figure draws of the shadow steps stand still between frame2 and frame3 (same surface record, same place in the world)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from surf import *; from tric import fifo
R={}
for rec in ('frame2','frame3'):
    m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); R[rec]=[]; print(rec,'eye',np.asarray(eye).round(3).tolist())
    for d in L:
        if d.step not in (8,9) or d.k!='SKIN': continue
        I=sm.indices(d).reshape(-1); U=np.unique(I); W=world2(d,U)
        c=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float64).reshape(512,4)
        R[rec].append((d.step,d.no,d.G.get(0x1680),d.G.get(0x181c),len(I)//3,int(fifo(I)),None if W is None else W,c[372:380].copy(),sm.indices(d).shape))
for a in R['frame2']:
    best=None
    for b in R['frame3']:
        if a[0]==b[0] and a[2:5]==b[2:5] and a[6] is not None and b[6] is not None and a[6].shape==b[6].shape:
            e=float(np.abs(a[6]-b[6]).max())
            if best is None or e<best[0]: best=(e,b[1])
    print('step',a[0],'no',a[1],'tri',a[4],'corners',a[5],'place',None if a[6] is None else a[6].mean(0).round(1).tolist(),'nearest in frame3:',best)
