"""which winding (sign of the area in window coordinates) do the faces have that the main view keeps? surfaces of the world that face up, seen from above by the camera and by the sun"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1])
for st in (12,8,9,17):
    O=[o for o in draws(m,(st,)) if not isinstance(o,tuple) and o.prim]; S=collections.Counter(); C=collections.Counter()
    for o in O:
        g=o.G; C[(hex(g.get(0x183c,0)),hex(g.get(0x1830,0)),hex(g.get(0x1834,0)),hex(g.get(0x1ea4,0)),hex(g.get(0xa34,0)))]+=1
        if (g.get(0x1740,2)&15)!=5 and (g.get(0x1740,2)&15)!=2: continue
        if skinned(o): continue
        I=indices(o)
        if I is None: continue
        u,inv=np.unique(I,return_inverse=True); W=world(o,u)
        if W is None: continue
        P=clip(o,W); T=inv.reshape(-1,3); w=P[:,3]; ok=(w[T]>1e-3).all(1); T=T[ok]
        if not len(T): continue
        X=P[:,0]/w*f32(g[0xa30]); Y=P[:,1]/w*f32(g[0xa34]); ar=(X[T[:,1]]-X[T[:,0]])*(Y[T[:,2]]-Y[T[:,0]])-(X[T[:,2]]-X[T[:,0]])*(Y[T[:,1]]-Y[T[:,0]])
        N=np.cross(W[T[:,1]]-W[T[:,0]],W[T[:,2]]-W[T[:,0]]); L=np.linalg.norm(N,axis=1); f=L>50; up=np.zeros(len(T)); up[f]=N[f,2]/L[f]
        for a,b in zip(np.sign(ar[f]),np.round(up[f])): S[(int(a),int(b))]+=1
    print('step',st,'(area sign, geometric normal z) ->',dict(S)); print('   states',C.most_common(4))
