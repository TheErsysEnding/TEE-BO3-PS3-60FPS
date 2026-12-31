import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1]); print('Kopf',['%x'%x for x in m.h],[('%x'%r[0],'%x'%r[1]) for r in m.R],'starts',['%x'%x for x in frame_start(m)])
S=collections.Counter(); eye=None
for st in (17,18,12):
    for o in [o for o in draws(m,(st,)) if not isinstance(o,tuple) and o.prim]:
        g=o.G
        if skinned(o) or not (g.get(0x1740,2)>>4&15): continue
        I=indices(o)
        if I is None: continue
        u,inv=np.unique(I,return_inverse=True); W=world(o,u)
        if W is None: continue
        if eye is None:
            # eye = point where x=y=w=0 of the view projection matrix
            q=vpm(o).astype(np.float64); A=q[:3][:,[0,1,3]].T; b=-q[3][[0,1,3]]; eye=np.linalg.solve(A,b); print('Auge',eye)
        P=clip(o,W); T=inv.reshape(-1,3); w=P[:,3]; T=T[(w[T]>1e-3).all(1)]
        if not len(T): continue
        X=P[:,0]/w*f32(g[0xa30]); Y=P[:,1]/w*f32(g[0xa34]); ar=(X[T[:,1]]-X[T[:,0]])*(Y[T[:,2]]-Y[T[:,0]])-(X[T[:,2]]-X[T[:,0]])*(Y[T[:,1]]-Y[T[:,0]])
        Z=W[T][:,:,2]; hz=(Z.max(1)-Z.min(1)<3)&(Z.max(1)<eye[2]-30)&(abs(ar)>20); hi=(Z.max(1)-Z.min(1)<3)&(Z.min(1)>eye[2]+30)&(abs(ar)>20)
        for a in np.sign(ar[hz]): S[(st,'floor',int(a))]+=1
        for a in np.sign(ar[hi]): S[(st,'above',int(a))]+=1
print(S)
