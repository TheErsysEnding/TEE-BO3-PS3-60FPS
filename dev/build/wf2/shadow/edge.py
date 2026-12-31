"""edge.py rec [bits]: how exactly do we know which texels the chip fills?  The sun maps drawn with corner positions rounded to 2^-bits, compared with the memory of the chip.
For every texel that differs: is there a triangle whose depth at this place is the chip's value, and how far (in texels) would its corners have to move so that it covers the texel centre?  Largest such distance = the safety margin that is needed"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import numba as nb
rec=sys.argv[1]; BITS=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [12]
@nb.njit(cache=True)
def tris2(X,Y,Z,T,S,Zb,Id,no,W,H,cull,pf,pu):
    for t in range(T.shape[0]):
        a,b,c=T[t]; x0,y0,x1,y1,x2,y2=X[a],Y[a],X[b],Y[b],X[c],Y[c]
        if S>0: x0=np.floor(x0*S+.5)/S; y0=np.floor(y0*S+.5)/S; x1=np.floor(x1*S+.5)/S; y1=np.floor(y1*S+.5)/S; x2=np.floor(x2*S+.5)/S; y2=np.floor(y2*S+.5)/S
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
@nb.njit(cache=True)
def near(X,Y,Z,T,Q,chip,mine,best,pf,pu,W,H,R,cull,lost):
    """Q: number of the differing texel or -1. best[q] = smallest movement (texels) with which some triangle with the chip's depth covers the centre; lost[q] = smallest movement with which the triangle that gave MY depth would lose the centre"""
    for t in range(T.shape[0]):
        a,b,c=T[t]; x0,y0,x1,y1,x2,y2=X[a],Y[a],X[b],Y[b],X[c],Y[c]; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if ar==0: continue
        z0,z1,z2=Z[a],Z[b],Z[c]; dzx=((z1-z0)*(y2-y0)-(z2-z0)*(y1-y0))/ar; dzy=((z2-z0)*(x1-x0)-(z1-z0)*(x2-x0))/ar; off=pf*max(abs(dzx),abs(dzy))+pu/16777216.; back=ar<0
        if ar<0: x1,x2,y1,y2=x2,x1,y2,y1
        ix0=max(int(np.ceil(min(x0,x1,x2)-R-.5)),0); iy0=max(int(np.ceil(min(y0,y1,y2)-R-.5)),0); ix1=min(int(np.floor(max(x0,x1,x2)+R-.5)),W-1); iy1=min(int(np.floor(max(y0,y1,y2)+R-.5)),H-1)
        A0,B0=-(y1-y0),x1-x0; A1,B1=-(y2-y1),x2-x1; A2,B2=-(y0-y2),x0-x2; n0,n1,n2=abs(A0)+abs(B0),abs(A1)+abs(B1),abs(A2)+abs(B2)
        if n0==0 or n1==0 or n2==0: continue
        for y in range(iy0,iy1+1):
            for x in range(ix0,ix1+1):
                q=Q[y,x]
                if q<0: continue
                px,py=x+.5,y+.5; e=min((A0*(px-x0)+B0*(py-y0))/n0,(A1*(px-x1)+B1*(py-y1))/n1,(A2*(px-x2)+B2*(py-y2))/n2); z=z0+dzx*(px-X[a])+dzy*(py-Y[a])+off; tol=3e-7+(abs(dzx)+abs(dzy))*.002
                if back and cull: e=min(e,-abs(ar)/(2*(abs(x1-x0)+abs(x2-x0)+abs(y1-y0)+abs(y2-y0))))   # a face turned away would first have to turn round
                if abs(z-chip[y,x])<=tol and -e<best[q]: best[q]=-e
                if abs(z-mine[y,x])<=tol and e>=-1e-9 and e<lost[q]: lost[q]=e
m=M(rec); G=[]; k=-1
for o in draws(m,(8,)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; continue
    I=indices(o)
    if I is None: continue
    u,inv=np.unique(I,return_inverse=True); W=world(o,u)
    if W is None: continue
    P=clip(o,W).astype(np.float64); g=o.G; G.append((k,P[:,0]*f32(g[0xa30])+f32(g[0xa20]),P[:,1]*f32(g[0xa34])+f32(g[0xa24]),P[:,2],inv.reshape(-1,3).astype(np.int64),1 if g.get(0x183c) else 0,f32(g[0xa78]),f32(g[0xa7c]),g.get(0x304,0) or o.vp in(0x31ba12f0,0x31bd6690)))
for k in (0,1):
    n=1024; r=m.arr(0xc0000000+0x1bb0000+k*1024*4096,n*n,'>u4').reshape(n,n); chip=((r>>8).astype(np.uint32)<<7).view(np.float32).astype(np.float64)
    for bits in BITS:
        Zb=np.zeros((n,n)); Id=np.full((n,n),-1,np.int32)
        for i,(kk,X,Y,Z,T,cu,pf,pu,sk) in enumerate(G):
            if kk==k: tris2(X,Y,Z,T,float(1<<bits) if bits<30 else 0.,Zb,Id,i,n,n,cu,pf,pu)
        cz=(Zb.astype(np.float32).view(np.uint32)>>7).astype(np.int64); d=np.abs(cz-(r>>8).astype(np.int64)); bad=d>16
        al=np.zeros((n,n)); ai=np.full((n,n),-1,np.int32)
        for i,(kk,X,Y,Z,T,cu,pf,pu,sk) in enumerate(G):
            if kk==k and sk: tris2(X,Y,Z,T,4096.,al,ai,i,n,n,cu,pf,pu)
        bad&=ai<0; ok=ai<0; d=d[ok]
        print(rec,'map',k,'texels touched by alpha-tested casters (left out here) %d;'%(ai>=0).sum(),'rounded to 2^-%d:'%bits,'equal in every bit %.3f %%, within 16 units %.4f %%, texels that differ more: %d'%(100*(d==0).mean(),100*(d<=16).mean(),bad.sum()))
    Q=np.full((n,n),-1,np.int64); Q[bad]=np.arange(bad.sum()); best=np.full(bad.sum()+1,9.); lost=np.full(bad.sum()+1,9.)
    for kk,X,Y,Z,T,cu,pf,pu,sk in G:
        if kk==k: near(X,Y,Z,T,Q,chip,Zb,best,pf,pu,n,n,.5,cu,lost)
    e=chip[bad]; need=np.where(e==0,lost[:-1],np.minimum(best[:-1],9)); h=np.sort(need[need<9]); print('   differing texels: chip has nothing there %d, chip value of a known triangle %d (movement needed: median %.6f, 99 %% %.6f, largest %.6f texels), unknown value %d'%((e==0).sum(),len(h),np.median(h) if len(h) else 0,h[int(.99*(len(h)-1))] if len(h) else 0,h[-1] if len(h) else 0,(need>=9).sum())); print('   ten largest',np.round(h[-10:],6).tolist())
    y,x=np.nonzero(bad); w=np.argsort(-need)[:12]; print('   worst:',[(int(Id[y[i],x[i]]),int(x[i]),int(y[i]),'%.5f'%need[i],'%.6f'%e[i],'%.6f'%Zb[y[i],x[i]]) for i in w])
    # every texel without explanation: triangles around it, their depth at the centre, their distance and how thin they are
    U=np.flatnonzero(need>=9); res=[]
    for q in U:
        px,py=x[q]+.5,y[q]+.5; C_=[]
        for i,(kk,X,Y,Z,T,cu,pf,pu,sk) in enumerate(G):
            if kk!=k: continue
            x0,y0,x1,y1,x2,y2=X[T[:,0]],Y[T[:,0]],X[T[:,1]],Y[T[:,1]],X[T[:,2]],Y[T[:,2]]; s=(np.minimum(np.minimum(x0,x1),x2)<=px+.05)&(np.maximum(np.maximum(x0,x1),x2)>=px-.05)&(np.minimum(np.minimum(y0,y1),y2)<=py+.05)&(np.maximum(np.maximum(y0,y1),y2)>=py-.05)
            for t in np.flatnonzero(s):
                a=[v[t] for v in (x0,y0,x1,y1,x2,y2)]; ar=(a[2]-a[0])*(a[5]-a[1])-(a[4]-a[0])*(a[3]-a[1])
                if ar==0: continue
                sg=1 if ar>0 else -1; e=[]
                for (ax,ay,bx,by) in ((a[0],a[1],a[2],a[3]),(a[2],a[3],a[4],a[5]),(a[4],a[5],a[0],a[1])): e.append(sg*(-(by-ay)*(px-ax)+(bx-ax)*(py-ay))/max(1e-12,abs(by-ay)+abs(bx-ax)))
                e=min(e)
                if e<-.05: continue
                z0,z1,z2=Z[T[t]]; gx=((z1-z0)*(a[5]-a[1])-(z2-z0)*(a[3]-a[1]))/ar; gy=((z2-z0)*(a[2]-a[0])-(z1-z0)*(a[4]-a[0]))/ar; zz=z0+gx*(px-a[0])+gy*(py-a[1])+pf*max(abs(gx),abs(gy))+pu/16777216.; L=abs(a[2]-a[0])+abs(a[3]-a[1])+abs(a[4]-a[0])+abs(a[5]-a[1])
                C_.append((abs(zz-chip[y[q],x[q]]),i,t,zz,e,ar,(abs(gx)+abs(gy))*(L+1)*(L+1)/abs(ar)/4096,sg))
        C_.sort(); cov=[c for c in C_ if c[4]>=0 and c[7]>0]; fit=[c for c in C_ if c[0]<=c[6]*2+1e-6 and c[7]>0]
        res.append((min((max(0.,-c[4]) for c in fit),default=9.),x[q],y[q],chip[y[q],x[q]],[tuple(float('%.6g'%v) for v in c) for c in C_[:3]]))
    res.sort(key=lambda z:-z[0]); print('   texels without explanation %d; explained by a thin triangle whose depth is badly defined (corner error 2^-12): %d, movement needed at most %.6f; still open %d'%(len(res),sum(r[0]<9 for r in res),max([r[0] for r in res if r[0]<9],default=0),sum(r[0]>=9 for r in res)))
    for r in res[:14]: print('     ',r)
