import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
import time, collections
t=time.time(); m=M('hf0'); O=draws(m,(8,9)); print(len(O),'%.1f s'%(time.time()-t)); print([ (hex(a),b) if isinstance(a,int) else 0 for a,b in [o for o in O if isinstance(o,tuple)]])
O=[o for o in O if not isinstance(o,tuple)]
K=collections.Counter((o.step,o.prim,hex(getattr(o,'vp',0))) for o in O); print(K)
cam=set()
for o in O[:40]:
    if not o.prim: print('CLEAR',hex(o.G[0x214]),hex(o.G.get(0x204))); continue
    I=indices(o); u,inv=np.unique(I,return_inverse=True); W=world(o,u); 
    if W is None: print(o.no,'no data',hex(o.G[0x1680])); continue
    P=clip(o,W); x=(P[:,0]*512+512); y=(-P[:,1]*512+512); print(o.no,'tri',len(I)//3,'verts',len(u),'world',W.min(0).round(),W.max(0).round(),'px %.0f..%.0f %.0f..%.0f z %.4f..%.4f w %.2f'%(x.min(),x.max(),y.min(),y.max(),P[:,2].min(),P[:,2].max(),P[:,3].max()))
