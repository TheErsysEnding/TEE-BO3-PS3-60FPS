"""win.py rec: draws all shadow maps of a recorded picture; per map: which draws own at least one texel at the end. Result in <rec>_maps.npz (depth, owner) and <rec>_draws.npy"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; from ras import *
import time, collections, pickle
rec=sys.argv[1]; t=time.time(); m=M(rec); O=[o for o in draws(m,(8,9)) if not isinstance(o,tuple)]; maps=[]; R=[]; cur=None
for o in O:
    if not o.prim:
        g=o.G; w,h=g[0x200]>>16,g[0x204]>>16; cur=dict(z=np.zeros((h,w),np.float64),i=np.full((h,w),-1,np.int32),t=np.full((h,w),-1,np.int32),off=g[0x214],y=g[0x204]&0xffff,step=o.step,n=0); maps.append(cur); continue
    k=len(maps)-1; I=indices(o); n=len(R); r=dict(map=k,step=o.step,no=o.no,vp=o.vp,fp=o.G[0x8e4],idx=len(I) if I is not None else 0,addr=o.addr,cullen=o.G.get(0x183c),vo=o.G[0x1680],io=o.G.get(0x181c,0),skin=skinned(o)); R.append(r)
    if I is None: r['miss']=1; continue
    u,inv=np.unique(I,return_inverse=True); W=world(o,u); r['verts']=len(u)
    if W is None: r['miss']=1; continue
    P=clip(o,W); g=o.G; sx,sy=f32(g[0xa30]),f32(g[0xa34]); ox,oy=f32(g[0xa20]),f32(g[0xa24])
    w=P[:,3].astype(np.float64); r['wmin']=float(w.min()); bad=w<=1e-6; w=np.where(bad,1e-6,w); X=P[:,0]/w*sx+ox; Y=P[:,1]/w*sy+oy; Z=P[:,2]/w; T=inv.reshape(-1,3)
    if bad.any(): T=T[~bad[T].any(1)]; r['near']=int(bad.sum())
    c=np.zeros(8,np.int64); tris(X.astype(np.float64),Y.astype(np.float64),Z.astype(np.float64),T,cur['z'],cur['i'],n,cur['z'].shape[1],cur['z'].shape[0],1 if g.get(0x183c) else 0,f32(g[0xa78]),f32(g[0xa7c]),c,cur['t'],0,0.,1.)
    r.update(cnt=c.tolist(),box=(float(X.min()),float(Y.min()),float(X.max()),float(Y.max()),float(Z.min()),float(Z.max())),wb=(W.min(0).tolist(),W.max(0).tolist()))
print('%.1f s'%(time.time()-t))
for k,c in enumerate(maps):
    L=[(i,r) for i,r in enumerate(R) if r['map']==k]; own=np.bincount(c['i'][c['i']>=0].ravel(),minlength=len(R)); 
    for i,r in L: r['own']=int(own[i])
    ok=[r for i,r in L if 'cnt' in r]; z=[r for r in ok if r['own']==0]; nor=[r for r in ok if r['cnt'][3]==0]; T=lambda q:sum(r['idx'] for r in q)//3
    print('map %d step %d target %x+%d %s: draws %d (tri %d, not in memory %d) | no texel inside the map: %d draws, %d tri | drawn but covered at the end: %d draws, %d tri | texels covered %.0f%%, layers %.2f | tri culled %d, without texel %d'%(k,c['step'],c['off'],c['y'],c['z'].shape,len(L),T([r for i,r in L]),len(L)-len(ok),len(nor),T(nor),len(z)-len(nor),T(z)-T(nor),100*(c['i']>=0).mean(),sum(r['cnt'][3] for r in ok)/c['z'].size,sum(r['cnt'][1] for r in ok),sum(r['cnt'][2] for r in ok)))
np.savez_compressed('@BO3@/build/wf2/shadow/%s_maps.npz'%rec,**{'%s%d'%(q,k):c[q].astype(np.float32 if q=='z' else np.int32) for k,c in enumerate(maps) for q in 'zit'}); pickle.dump(R,open('@BO3@/build/wf2/shadow/%s_draws.pkl'%rec,'wb'))
