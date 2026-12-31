"""dep2.py: values of the depth picture for the effects (X32 float at ca0000, 960x720) at the end of the recorded picture; own depth of all corners of the effects"""
import sys; A=sys.argv[1:] or ['frame2','frame3']; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *
for rec in A:
    m=M(rec); D=draws(m,[36]); d=D[1]; off=d.G[0x1a20]; pitch=0
    a=m.arr(0xc0000000+off,960*720,'>f4'); 
    for p in (3840,4096): 
        b=m.arr(0xc0000000+off,p//4*720,'>f4').reshape(720,-1)[:,:960].astype(np.float32); g=np.abs(np.diff(b,axis=0)); print(rec,'pitch',p,'mean step to the next line',float(np.nanmean(g)))
    b=m.arr(0xc0000000+off,960*720,'>f4').astype(np.float32); print('min %.6g max %.9g; above 1: %d (min %.9g), 0.98..1: %d, zero %d, nan %d'%(np.nanmin(b),np.nanmax(b),(b>1).sum(),b[b>1].min() if (b>1).any() else 0,((b>.98)&(b<=1)).sum(),(b==0).sum(),np.isnan(b).sum()))
    if (b>1).any(): q=b[b>1]; print('distances of the weapon pixels',np.percentile(.0015625/(q-1),[0,1,10,50,90,99,100]).round(2),'different values',len(np.unique(q)))
    mx=0; T=[]
    for d in D:
        if not d.prim: continue
        U=np.unique(indices(d)); p=attr(d,0,U); f=lambda c:np.frombuffer(np.array(d.C[c],'>u4').tobytes(),'>f4').astype(np.float64) if d.C[c].dtype.kind in 'ui' else np.array(d.C[c],np.float64)
        W=np.c_[p[:,:3]*f(392)[3]+f(392)[:3],np.ones(len(p))]; V=W@np.array([f(376),f(377),f(378),f(379)]); P_=V@np.array([f(372),f(373),f(374),f(375)]); w=P_[:,3]; ok=w>.05; z=P_[:,2]/w; T.append((d.no,float(w[ok].min()) if ok.any() else 0,float(w.max()),float(z[ok].max()) if ok.any() else 0,float(z[ok].min()) if ok.any() else 0))
    T.sort(key=lambda t:-t[3]); print('own depth, largest:',[tuple('%.4g'%x for x in t) for t in T[:6]]); print('nearest w',sorted(t[1] for t in T)[:8])
    print('proj',[f(c).round(5).tolist() for c in (372,373,374,375)])
