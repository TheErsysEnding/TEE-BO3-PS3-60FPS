"""lampfig.py rec: where the figure draws of the shadow steps lie in the clip space of their map"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *; from tric import fifo
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json')
bb={}
for d in L:
    if d.k=='SKIN' and d.step in (8,9,14,15,20,31):
        bb.setdefault((d.G.get(0x1680),d.G.get(0x181c)),[]).append((d.step,d.no))
for d in L:
    if d.step not in (8,9) or d.k!='SKIN': continue
    I=sm.indices(d).reshape(-1); U,inv=np.unique(I,return_inverse=True); W=world2(d,U)
    c=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float64).reshape(512,4)
    P=W.astype(float); H=np.stack([P[:,0]*c[372+0,q]+P[:,1]*c[373,q]+P[:,2]*c[374,q]+c[375,q] for q in range(4)],1)
    x=H[:,0]/H[:,3]; y=H[:,1]/H[:,3]; nt=len(I)//3; T=inv.reshape(-1,3); X=np.stack([x[T],y[T]],2)
    area=(X[:,1,0]-X[:,0,0])*(X[:,2,1]-X[:,0,1])-(X[:,1,1]-X[:,0,1])*(X[:,2,0]-X[:,0,0])
    print('step',d.step,'no',d.no,'tri',nt,'corners',int(fifo(I)),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f w %.1f..%.1f'%(x.min(),x.max(),y.min(),y.max(),H[:,2].min(),H[:,2].max(),H[:,3].min(),H[:,3].max()),'area>0 %d <0 %d'%((area>0).sum(),(area<0).sum()),'also in',[k for k in bb[(d.G.get(0x1680),d.G.get(0x181c))] if k!=(d.step,d.no)],'vp',{hex(k):hex(d.G[k]) for k in (0x1830,0x183c,0x1834,0x200,0x204,0xa00,0xa04) if k in d.G})
