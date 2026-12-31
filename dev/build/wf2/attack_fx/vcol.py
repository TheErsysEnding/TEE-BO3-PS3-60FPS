"""vcol.py: does the colour / alpha / blend factor / soft scale / tex coordinate frame change between the corners of one triangle of the effect draws"""
import sys; A=sys.argv[1:] or ['frame2','frame3']; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *
for rec in A:
    m=M(rec); print(rec)
    for d in draws(m,[36]):
        if not d.prim: continue
        I=indices(d)
        if I is None: print(d.no,'no indices'); continue
        U,inv=np.unique(I,return_inverse=True); c=attr(d,3,U); b=attr(d,9,U); uv=attr(d,8,U); p=attr(d,0,U)
        if c is None: print(d.no,'no data'); continue
        T=inv.reshape(-1,3) if d.prim==5 else None
        if T is None: print(d.no,'prim',d.prim,len(I)); continue
        ct=c[T]; dv=(ct.max(1)-ct.min(1)); bt=b[T]; db=(bt.max(1)-bt.min(1)); print('%3d tri %4d colour varies in %4d (max %.3f) alpha varies in %4d (max %.3f) | f varies %4d, y varies %4d max %.3f, soft varies %4d | y %.2f..%.2f'%(d.no,len(T),(dv[:,:3].max(1)>0).sum(),dv[:,:3].max(),(dv[:,3]>0).sum(),dv[:,3].max(),(db[:,0]>0).sum(),(db[:,1]>0).sum(),db[:,1].max(),(db[:,2]>0).sum(),bt[:,:,1].min(),bt[:,:,1].max()), 'uv eq %.2f'%((uv[:,:2]==uv[:,2:4]).all(1).mean()))
