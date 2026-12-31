"""vstat.py rec: vertex data of the effect draws (step 36): blend factor of the two frames, equal texture coordinates, softness, colour"""
import sys; A=sys.argv[1:] or ['frame1']; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *; import tx
m=M(A[0]); n=0
for d in draws(m,[36]):
    if not d.prim: continue
    I=indices(d)
    if I is None: print(d.no,'no indices'); continue
    U=np.unique(I); uv=attr(d,8,U); b=attr(d,9,U); c=attr(d,3,U); p=attr(d,0,U)
    if uv is None or b is None: print(d.no,'no data'); continue
    eq=(uv[:,0:2]==uv[:,2:4]).all(1).mean(); f=b[:,0]
    print('%2d prim %d idx %4d vert %4d | f min %.3f max %.3f zero %3.0f%% | uv equal %3.0f%% | t1.y %.3f..%.3f soft %.3f..%.3f | rgb %.2f..%.2f a %.2f..%.2f zero alpha %3.0f%% | vp %x fp %x blend %s'%(d.no,d.prim,len(I),len(U),f.min(),f.max(),100*(f==0).mean(),100*eq,b[:,1].min(),b[:,1].max(),b[:,2].min(),b[:,2].max(),c[:,:3].min(),c[:,:3].max(),c[:,3].min(),c[:,3].max(),100*(c[:,3]==0).mean(),d.vp,d.G.get(0x8e4,0),'%x %x'%(d.G.get(0x314,0),d.G.get(0x318,0))))
