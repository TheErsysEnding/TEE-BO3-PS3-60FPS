"""edge3.py rec...: smallest movement mu (texels, every corner coordinate) with which the calculated coverage explains the chip's value in every differing texel of the sun maps:
chip = depth of a triangle j with distance e_j >= -mu, and every front-facing triangle with a larger depth has e_i <= mu.  Texels touched by alpha-tested casters are left out"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import numba as nb
@nb.njit(cache=True)
def tris2(X,Y,Z,T,S,Zb,Id,no,W,H,cull,pf,pu):
    for t in range(T.shape[0]):
        a,b,c=T[t]; x0,y0,x1,y1,x2,y2=X[a],Y[a],X[b],Y[b],X[c],Y[c]
        x0=np.floor(x0*S+.5)/S; y0=np.floor(y0*S+.5)/S; x1=np.floor(x1*S+.5)/S; y1=np.floor(y1*S+.5)/S; x2=np.floor(x2*S+.5)/S; y2=np.floor(y2*S+.5)/S
        ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if ar==0 or (cull and ar<0): continue
        z0,z1,z2=Z[a],Z[b],Z[c]; dzx=((z1-z0)*(y2-y0)-(z2-z0)*(y1-y0))/ar; dzy=((z2-z0)*(x1-x0)-(z1-z0)*(x2-x0))/ar; off=pf*max(abs(dzx),abs(dzy))+pu/16777216.
        if ar<0: x1,x2,y1,y2=x2,x1,y2,y1
        ix0=max(int(np.ceil(min(x0,x1,x2)-.5)),0); iy0=max(int(np.ceil(min(y0,y1,y2)-.5)),0); ix1=min(int(np.floor(max(x0,x1,x2)-.5)),W-1); iy1=min(int(np.floor(max(y0,y1,y2)-.5)),H-1)
        A0,B0=-(y1-y0),x1-x0; A1,B1=-(y2-y1),x2-x1; A2,B2=-(y0-y2),x0-x2
        t0=A0>0 or (A0==0 and B0>0); t1=A1>0 or (A1==0 and B1>0); t2=A2>0 or (A2==0 and B2>0)
        for y in range(iy0,iy1+1):
            py=y+.5
            for x in range(ix0,ix1+1):
                px=x+.5; e0=A0*(px-x0)+B0*(py-y0)
                if e0<0 or (e0==0 and not t0): continue
                e1=A1*(px-x1)+B1*(py-y1)
                if e1<0 or (e1==0 and not t1): continue
                e2=A2*(px-x2)+B2*(py-y2)
                if e2<0 or (e2==0 and not t2): continue
                z=z0+dzx*(px-X[a])+dzy*(py-Y[a])+off
                if z<0 or z>1: continue
                if z>Zb[y,x]: Zb[y,x]=z; Id[y,x]=no
for rec in sys.argv[1:]:
    m=M(rec); G=[]; k=-1
    for o in draws(m,(8,)):
        if isinstance(o,tuple): continue
        if not o.prim: k+=1; continue
        I=indices(o)
        if I is None: print('no indices: draw %x'%o.addr); continue
        u,inv=np.unique(I,return_inverse=True); W=world(o,u)
        if W is None: continue
        P=clip(o,W).astype(np.float64); g=o.G; G.append((k,P[:,0]*f32(g[0xa30])+f32(g[0xa20]),P[:,1]*f32(g[0xa34])+f32(g[0xa24]),P[:,2],inv.reshape(-1,3).astype(np.int64),1 if g.get(0x183c) else 0,f32(g[0xa78]),f32(g[0xa7c]),o.vp in(0x31ba12f0,0x31bd6690),skinned(o)))
    for k in (0,1):
        n=1024; r=m.arr(0xc0000000+0x1bb0000+k*1024*4096,n*n,'>u4').reshape(n,n); chip=((r>>8).astype(np.uint32)<<7).view(np.float32).astype(np.float64); Zb=np.zeros((n,n)); Id=np.full((n,n),-1,np.int32); al=np.zeros((n,n)); ai=Id.copy()
        for i,(kk,X,Y,Z,T,cu,pf,pu,a,sk) in enumerate(G):
            if kk==k: tris2(X,Y,Z,T,4096.,Zb,Id,i,n,n,cu,pf,pu)
            if kk==k and a: tris2(X,Y,Z,T,4096.,al,ai,i,n,n,cu,pf,pu)
        cz=(Zb.astype(np.float32).view(np.uint32)>>7).astype(np.int64); d=np.abs(cz-(r>>8).astype(np.int64)); bad=(d>16)&(ai<0); Y_,X_=np.nonzero(bad); out=[]
        for q in range(len(Y_)):
            px,py=X_[q]+.5,Y_[q]+.5; ch=chip[Y_[q],X_[q]]; C_=[(1e-9,0.,9.,-1,-1)]                 # nothing drawn = value 0
            for i,(kk,X,Y,Z,T,cu,pf,pu,a,sk) in enumerate(G):
                if kk!=k: continue
                x0,y0,x1,y1,x2,y2=X[T[:,0]],Y[T[:,0]],X[T[:,1]],Y[T[:,1]],X[T[:,2]],Y[T[:,2]]; s=(np.minimum(np.minimum(x0,x1),x2)<=px+.05)&(np.maximum(np.maximum(x0,x1),x2)>=px-.05)&(np.minimum(np.minimum(y0,y1),y2)<=py+.05)&(np.maximum(np.maximum(y0,y1),y2)>=py-.05)
                for t in np.flatnonzero(s):
                    a=[v[t] for v in (x0,y0,x1,y1,x2,y2)]; ar=(a[2]-a[0])*(a[5]-a[1])-(a[4]-a[0])*(a[3]-a[1]); L=abs(a[2]-a[0])+abs(a[3]-a[1])+abs(a[4]-a[0])+abs(a[5]-a[1])
                    if ar==0: continue
                    sg=1 if ar>0 else -1; e=[]
                    for (ax,ay,bx,by) in ((a[0],a[1],a[2],a[3]),(a[2],a[3],a[4],a[5]),(a[4],a[5],a[0],a[1])): e.append(sg*(-(by-ay)*(px-ax)+(bx-ax)*(py-ay))/max(1e-12,abs(by-ay)+abs(bx-ax)))
                    e=min(e)
                    if sg<0 and cu: e=min(e,-abs(ar)/(2*L))                                        # facing away: would have to turn round first
                    if e<-.05: continue
                    z0,z1,z2=Z[T[t]]; gx=((z1-z0)*(a[5]-a[1])-(z2-z0)*(a[3]-a[1]))/ar; gy=((z2-z0)*(a[2]-a[0])-(z1-z0)*(a[4]-a[0]))/ar; zz=z0+gx*(px-a[0])+gy*(py-a[1])+pf*max(abs(gx),abs(gy))+pu/16777216.
                    C_.append((8e-6+2*(abs(gx)+abs(gy))*(1/4096+(L+1)**2/abs(ar)/8192),zz,e,i,int(t)))
            best=(9.,)
            for c in C_:
                if abs(c[1]-ch)>c[0]: continue
                mu=max([0.,-c[2]]+[b[2] for b in C_ if b[1]-b[0]>ch])
                if mu<best[0]: best=(mu,c)
            out.append((best[0],int(X_[q]),int(Y_[q]),float(ch),float(Zb[Y_[q],X_[q]]),best[1:],sorted(C_,key=lambda c:-c[1])[:4]))
        out.sort(key=lambda z:-z[0]); a=np.array([o[0] for o in out]); h=a[a<9]; print('%s map %d: %d texels of %d differ (alpha-tested casters touch %d others); explained by a movement: %d, largest needed %s texels; not explained %d'%(rec,k,len(out),n*n,(ai>=0).sum(),len(h),['%.6f'%x for x in h[:6]],(a>=9).sum()))
        for o in out:
            if o[0]>=.001: print('    ',o[:5],[(round(c[1],6),round(c[2],5),c[3],c[4],G[c[3]][9]) for c in o[6]])
