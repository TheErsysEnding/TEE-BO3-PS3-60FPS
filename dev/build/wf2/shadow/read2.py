"""read2.py rec: visible points of the main view (depth of step 12 drawn by ras.py) projected into the shadow maps; texels within RAD texels of a visible point count as read. Result: <rec>_read<k>.npy and the numbers per map"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; from ras import *
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; RAD=int(sys.argv[2]) if len(sys.argv)>2 else 4; m=M(rec); W_,H_=960,720
Z=np.full((H_,W_),0.,np.float64); I_=np.full((H_,W_),-1,np.int32); T_=I_.copy(); cnt=np.zeros(8,np.int64); vm=None; miss=0
for st in (12,):
    for n,o in enumerate(o for o in draws(m,(st,)) if not isinstance(o,tuple) and o.prim):
        I=indices(o)
        if I is None: miss+=1; continue
        u,inv=np.unique(I,return_inverse=True); W=world(o,u)
        if W is None: miss+=1; continue
        g=o.G; P=clip(o,W)
        if st==12 and vm is None and not skinned(o): vm=vpm(o).astype(np.float64); EYE=-np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4)[379,:3].astype(np.float64); print('eye',EYE); G0=dict(g); print('func %x'%g.get(0xa6c,0),'depth range %.3f %.3f'%(f32(g.get(0x394,0)),f32(g.get(0x398,0x3f800000))),'scale',[f32(g[x]) for x in (0xa30,0xa34,0xa38)],'off',[f32(g[x]) for x in (0xa20,0xa24,0xa28)],'offset en %x'%g.get(0xa68,0))
        w=P[:,3].astype(np.float64); bad=w<=1e-4; w=np.where(bad,1e-4,w); X=P[:,0]/w*f32(g[0xa30])+f32(g[0xa20]); Y=P[:,1]/w*f32(g[0xa34])+f32(g[0xa24]); T=inv.reshape(-1,3); T=T[~bad[T].any(1)]
        if len(T): tris(X,Y,1/w,T,Z,I_,n+100000*(st-11),W_,H_,1 if g.get(0x183c) else 0,0.,0.,cnt,T_,0,0.,-1/float(vpm(o)[3,2]))     # 1/w = nearer is larger, exact enough here
print('main view: draws not in memory',miss,'covered %.3f'%(Z>0).mean())
Y,X=np.mgrid[0:H_,0:W_]; w=np.where(Z>0,1/np.maximum(Z,1e-12),np.nan); g=G0; nx=(X+.5-f32(g[0xa20]))/f32(g[0xa30]); ny=(Y+.5-f32(g[0xa24]))/f32(g[0xa34])
# world position from x y w: rows of the matrix with x, y, w outputs
A=vm[:3][:,[0,1,3]].T; b=vm[3][[0,1,3]]; Ai=np.linalg.inv(A); C=np.stack([nx*w-b[0],ny*w-b[1],w-b[2]],-1)@Ai.T+EYE; ok=np.isfinite(C[...,0]); print('depth max',np.nanmax(w),'min',np.nanmin(w)); np.save(D_+rec+'_world.npy',C.astype(np.float32))
R=pickle.load(open(D_+rec+'_draws.pkl','rb')); Q=np.load(D_+rec+'_maps.npz'); SM=[]; k=-1
for o in draws(m,(8,9)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; continue
    if len(SM)==k: SM.append((vpm(o).astype(np.float64),dict(o.G)))
T=lambda q:sum(r['idx'] for r in q)//3; done=np.zeros((H_,W_),bool)
for k,(v,g) in enumerate(SM):
    n=1024 if k<2 else 512; h=C[ok]@v[:3]+v[3]; q=h[:,3]; f=q>1e-4; x=h[f,0]/q[f]*n/2+n/2; y=-h[f,1]/q[f]*n/2+n/2; ins=(x>-RAD)&(x<n+RAD)&(y>-RAD)&(y<n+RAD); u=np.zeros((n+2*RAD+4,n+2*RAD+4),bool); xi=np.floor(x[ins]).astype(int)+RAD+1; yi=np.floor(y[ins]).astype(int)+RAD+1; u[yi,xi]=True
    c=u.astype(np.int32).cumsum(0).cumsum(1); c=np.pad(c,((1,0),(1,0))); s=u.shape[0]; a0=np.clip(np.arange(s)-RAD,0,s); a1=np.clip(np.arange(s)+RAD+1,0,s); r=(c[a1][:,a1]-c[a0][:,a1]-c[a1][:,a0]+c[a0][:,a0])>0; r=r[RAD+1:RAD+1+n,RAD+1:RAD+1+n]; np.save(D_+'%s_read%d.npy'%(rec,k),r)
    i=Q['i%d'%k]; ow=np.bincount(i[r&(i>=0)],minlength=len(R)); L=[(j,q) for j,q in enumerate(R) if q['map']==k]; a=[q for j,q in L if q.get('own',0)>0]; b=[q for j,q in L if ow[j]>0]
    for j,q in L: q['read']=int(ow[j])
    print('map %d: visible points inside %.1f%%, texels read (radius %d) %.1f%% of the map | draws %d tri %d; own a texel %d tri %d; own a texel that may be read: %d tri %d'%(k,100*ins.sum()/ok.sum(),RAD,100*r.mean(),len(L),T([q for j,q in L]),len(a),T(a),len(b),T(b)))
pickle.dump(R,open(D_+rec+'_draws.pkl','wb'))
