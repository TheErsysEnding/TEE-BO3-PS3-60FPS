"""zrange.py rec steps: z/w and w of the corners of the effect draws, depth range of the chip, clip control"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *
import collections
m=M(A[0]); seen=collections.Counter()
for d in draws(m,[int(x) for x in A[1].split(',')]):
    if not d.prim: continue
    c=d.C.astype('>u4').tobytes(); c=np.frombuffer(c,'>f4').astype(np.float32).reshape(512,4)
    g=d.G; vp=[round(f32(g.get(x,0)),6) for x in (0xa28,0xa38)]; key=(d.step,tuple(np.round(c[372:376,2:].ravel(),7)),tuple(vp),round(f32(g.get(0x394,0)),5),round(f32(g.get(0x398,0)),5),'%x'%g.get(0x1d7c,0),tuple(np.round(c[466],6)),tuple(np.round(c[467],6)))
    if d.step==36:
        I=np.unique(indices(d)); p=attr(d,0,I); q=p[:,0:1]*c[372]+p[:,1:2]*c[373]+p[:,2:3]*c[374]+c[375]
        zz=q[:,2]/q[:,3]; ok=q[:,3]>0
        print(d.no,'w %.2f..%.2f z/w %.6f..%.6f'%(q[:,3].min(),q[:,3].max(),zz.min(),zz.max()))
    seen[key]+=1
for k,n in seen.items(): print(n,k)
