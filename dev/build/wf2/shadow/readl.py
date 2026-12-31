"""readl.py rec: corrected reading of the lamp maps: the lamp matrices are relative to the lamp's position (constant c411 of the list), read2.py had used world positions.
Visible points of the main view (saved by read2.py as <rec>_world.npy) inside every lamp volume, texels they can read, draws that own such a texel"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; RAD=int(sys.argv[2]) if len(sys.argv)>2 else 4; m=M(rec); C=np.load(D_+rec+'_world.npy').astype(np.float64); ok=np.isfinite(C[...,0]); R=pickle.load(open(D_+rec+'_draws.pkl','rb')); Q=np.load(D_+rec+'_maps.npz'); SM=[]; k=-1
for o in draws(m,(8,9)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; continue
    if len(SM)==k: SM.append((vpm(o).astype(np.float64),np.frombuffer(o.C[411].astype('>u4').tobytes(),'>f4').astype(np.float64)[:3],o.G[0x214] if 0x214 in o.G else 0))
T=lambda q:sum(r['idx'] for r in q)//3
for k,(v,e,off) in enumerate(SM):
    n=1024 if k<2 else 512; h=(C[ok]-e)@v[:3]+v[3]; q=h[:,3]; f=q>1e-4; x=h[f,0]/q[f]*n/2+n/2; y=-h[f,1]/q[f]*n/2+n/2; z=h[f,2]/q[f]; ins=(x>-RAD)&(x<n+RAD)&(y>-RAD)&(y<n+RAD); inz=ins&(z>=0)&(z<=1)
    u=np.zeros((n+2*RAD+4,n+2*RAD+4),bool); xi=np.floor(x[ins]).astype(int)+RAD+1; yi=np.floor(y[ins]).astype(int)+RAD+1; u[yi,xi]=True
    c=u.astype(np.int32).cumsum(0).cumsum(1); c=np.pad(c,((1,0),(1,0))); s=u.shape[0]; a0=np.clip(np.arange(s)-RAD,0,s); a1=np.clip(np.arange(s)+RAD+1,0,s); r=(c[a1][:,a1]-c[a0][:,a1]-c[a1][:,a0]+c[a0][:,a0])>0; r=r[RAD+1:RAD+1+n,RAD+1:RAD+1+n]
    if k>1: np.save(D_+'%s_read%d.npy'%(rec,k),r)
    i=Q['i%d'%k]; ow=np.bincount(i[r&(i>=0)],minlength=len(R)); L=[(j,q) for j,q in enumerate(R) if q['map']==k]; a=[q for j,q in L if q.get('own',0)>0]; b=[q for j,q in L if ow[j]>0]
    for j,q in L: q['read']=int(ow[j])
    print('map %d origin %s: visible points inside %.2f%% (also in front of the far plane %.2f%%), texels read (radius %d) %.1f%% of the map | draws %d tri %d; own a texel %d tri %d; own a texel that may be read: %d tri %d'%(k,np.round(e),100*ins.sum()/ok.sum(),100*inz.sum()/ok.sum(),RAD,100*r.mean(),len(L),T([q for j,q in L]),len(a),T(a),len(b),T(b)))
pickle.dump(R,open(D_+rec+'_draws.pkl','wb'))
