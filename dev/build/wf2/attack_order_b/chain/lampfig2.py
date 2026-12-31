"""lampfig2.py rec: the figure draws of the lamp maps, also the ones with more than 122 bones (matrices out of the vertex texture)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *; from tric import fifo
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json')
S=[d for d in L if d.step==9 and d.k=='SKIN']; big=[d for d in S if sm.world(d,np.unique(sm.indices(d).reshape(-1))) is None]; print(rec,'draws',len(S),'over the texture',len(big)); texbones(m,big)
R=match(m,L)
for d in S:
    I=sm.indices(d).reshape(-1); U,inv=np.unique(I,return_inverse=True); W=world2(d,U)
    c=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float64).reshape(512,4)
    P=W.astype(float); H=np.stack([P[:,0]*c[372,q]+P[:,1]*c[373,q]+P[:,2]*c[374,q]+c[375,q] for q in range(4)],1); w=H[:,3]
    r=R.get(drawkey(d))
    print('no',d.no,'tri',len(I)//3,'corners',int(fifo(I)),'record',hex(r[0]) if r else None,'world',P.min(0).round(1),P.max(0).round(1),'\n   c392',c[392].round(3),'\n   w %.1f..%.1f  x+w %.1f..%.1f  w-x %.1f..%.1f  y+w %.1f..%.1f  w-y %.1f..%.1f  z %.2f..%.2f'%(w.min(),w.max(),(H[:,0]+w).min(),(H[:,0]+w).max(),(w-H[:,0]).min(),(w-H[:,0]).max(),(H[:,1]+w).min(),(H[:,1]+w).max(),(w-H[:,1]).min(),(w-H[:,1]).max(),H[:,2].min(),H[:,2].max()))
print('c372..c379',c[372:380].round(4).tolist())
