"""study.py frame3 frame2: how much smaller could the drawn area of the effect sprites (step 36) be with finer outlines than the box of part2?
box = part2's idea (own calculation), rN = N strips of equal width with a box each (along x or along y, the better one), tN = N strips with slanted top and bottom (common corners at the lines between)
Every shape contains all texels that change something, widened by the margin of 3.3 pixels."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,numpy as np; sys.dont_write_bytecode=True; H='@BO3@/build/wf2/attack_sprite/'; sys.path[:0]=[H,'@BO3@/build/wf2/mem']; A=sys.argv[1:] or ['frame3','frame2']; sys.argv=['x',A[0]]
from sprite import draws,half
from marg0 import clip,vec
from cells import level
import area2
from area2 import T2n,entry,TAN
sys.argv=['x','new','fire']
N=64
def alpha(m,off,w,h,five):
    bw,bh=(w+3)//4,(h+3)//4; n=bw*bh*(16 if five else 8); b=m.b(0xc0000000+off,n)
    if b is None: return None
    q=np.frombuffer(b,np.uint8).reshape(bh,bw,-1)
    if five:
        a0=q[...,0].astype(np.int32); a1=q[...,1].astype(np.int32); bits=np.zeros((bh,bw),np.uint64)
        for i in range(6): bits|=q[...,2+i].astype(np.uint64)<<np.uint64(8*i)
        P=np.zeros((bh,bw,8)); P[...,0]=a0; P[...,1]=a1; hi=a0>a1
        for i in range(2,8): P[...,i]=np.where(hi,((8-i)*a0+(i-1)*a1)/7,((6-i)*a0+(i-1)*a1)/5 if i<6 else 0 if i==6 else 255)
        idx=np.stack([(bits>>np.uint64(3*i))&np.uint64(7) for i in range(16)],-1).astype(np.int64)
    else:
        c0=q[...,0].astype(np.int32)|q[...,1].astype(np.int32)<<8; c1=q[...,2].astype(np.int32)|q[...,3].astype(np.int32)<<8; P=np.full((bh,bw,4),255.); P[...,3]=np.where(c0>c1,255,0)
        idx=np.stack([(q[...,4+(i>>2)]>>(2*(i&3)))&3 for i in range(16)],-1).astype(np.int64)
    return np.take_along_axis(P,idx,-1).reshape(bh,bw,4,4).transpose(0,2,1,3).reshape(4*bh,4*bw)[:h,:w]
TX={}
def grid(m,off,w,h,five,nx,ny,c,al):
    """N x N raster of the cell: which of its squares hold a texel that changes something (level 0, limit by the brightness), one texel of the filter included"""
    k=(off,w,h)
    if k not in TX: TX[k]=alpha(m,off,w,h,five)
    X=TX[k]; cw,ch=w//nx,h//ny; x0,y0=(c%nx)*cw,(c//nx)*ch; Y=X[y0:y0+ch,x0:x0+cw]*al>=.5*255
    ys,xs=np.nonzero(Y); G=np.zeros((N,N),bool)
    # a texel acts from its left neighbour's centre to its right neighbour's centre: half a texel to each side of its own square
    lo=lambda p,n: np.clip(((p-.5)/n*N),0,N-1e-6).astype(int); hi=lambda p,n: np.clip(np.ceil((p+1.5)/n*N)-1,0,N-1).astype(int)
    a,b,d,e=lo(xs,cw),hi(xs,cw),lo(ys,ch),hi(ys,ch); S=np.zeros((N+1,N+1),int); np.add.at(S,(d,a),1); np.add.at(S,(e+1,a),-1); np.add.at(S,(d,b+1),-1); np.add.at(S,(e+1,b+1),1); return S.cumsum(0).cumsum(1)[:N,:N]>0
def widen(G,mx,my):
    """widened by mx, my squares (whole numbers)"""
    S=np.zeros((N+1,N+1),int); ys,xs=np.nonzero(G); a,b,d,e=np.maximum(xs-mx,0),np.minimum(xs+mx,N-1),np.maximum(ys-my,0),np.minimum(ys+my,N-1); np.add.at(S,(d,a),1); np.add.at(S,(e+1,a),-1); np.add.at(S,(d,b+1),-1); np.add.at(S,(e+1,b+1),1); return S.cumsum(0).cumsum(1)[:N,:N]>0
def box(G):
    ys,xs=np.nonzero(G); return [] if not len(xs) else [(xs.min()/N,ys.min()/N,(xs.max()+1)/N,(ys.max()+1)/N)]
def quad(b): return [(b[0],b[3]),(b[0],b[1]),(b[2],b[1]),(b[2],b[3])]
def rects(G,n):
    r=[]
    for i in range(n):
        Z=np.zeros_like(G); Z[:,i*N//n:(i+1)*N//n]=G[:,i*N//n:(i+1)*N//n]; r+=[quad(b) for b in box(Z)]
    return r
def merge(r): return r
def slant(G,n):
    """n strips between the left and the right end with common corners: smallest area, heights in steps of 1/32"""
    B=box(G)
    if not B: return []
    x0,x1=int(B[0][0]*N),int(round(B[0][2]*N)); X=[x0+(x1-x0)*i//n for i in range(n+1)]; X=sorted(set(X)); K=33; hs=np.arange(K)/32*N
    top=np.full(N,N+0.); bot=np.zeros(N)
    for x in range(x0,x1):
        ys=np.nonzero(G[:,x])[0]
        if len(ys): top[x]=ys.min(); bot[x]=ys.max()+1
    def solve(f,sign):          # sign +1: lower border (y >= f), -1: upper border (y <= f)
        cost=np.zeros(K); back=[]
        for a,b in zip(X,X[1:]):
            c=np.empty((K,K)); ok=np.ones((K,K),bool)
            for x in range(a,b):
                for e in (x,x+1):          # the border must hold over the whole square
                    t=(e-a)/(b-a); y=hs[:,None]*(1-t)+hs[None,:]*t; ok&=(y>=f[x]-1e-9) if sign>0 else (y<=f[x]+1e-9)
            h=(hs[:,None]+hs[None,:])/2*(b-a); c=np.where(ok,cost[:,None]+(h if sign>0 else -h),1e9); back.append(c.argmin(0)); cost=c.min(0)
        j=int(cost.argmin()); r=[j]
        for q in back[::-1]: j=int(q[j]); r.append(j)
        return [hs[i]/N for i in r[::-1]]
    lo=solve(bot,1); up=solve(np.where(top>=N,N,top),-1); return [[(a/N,lo[i+1-1]),(a/N,up[i]),(b/N,up[i+1]),(b/N,lo[i+1])] for i,(a,b) in enumerate(zip(X,X[1:]))]
def turn(p): return [[(y,x) for x,y in q] for q in p]
SH=['game','part2','box','r2','r4','r8','t1','t2','t4','t2/box if small gain']
if __name__=='__main__':
    for rec in A:
        m,D=draws(rec); tot=collections.Counter(); n=0; per=collections.defaultdict(collections.Counter); big=[]
        for d in D:
            G=d['G']; o0=G.get(0x1680,0); f0=G.get(0x1740,0); f8=G.get(0x1760,0)
            if f0&0xffff!=0x2842 or f8&0xffff!=0x2843 or o0>>31: continue
            t0=G[0x1a00]&0x0fffffff; w,h=G[0x1a18]>>16,G[0x1a18]&0xffff; fm=G[0x1a04]>>8&0x9f; I=d['I']
            if len(I)%6: continue
            MV=np.array([vec(d['C'],i) for i in (376,377,378,379)]); MP=np.array([vec(d['C'],i) for i in (372,373,374,375)]); off=vec(d['C'],392)
            def scr(p): q=p*off[3]+off[:3]; return (q[0]*MV[0]+q[1]*MV[1]+q[2]*MV[2]+MV[3])@MP
            cam=vec(d['C'],411)[:3]; F3=np.array([vec(d['C'],i)[3] for i in (372,373,374)])
            for k in range(0,len(I),6):
                q=[I[k],I[k+1],I[k+2],I[k+4]]
                if I[k+3]!=I[k+2] or I[k+5]!=I[k] or q!=list(range(q[0],q[0]+4)): continue
                raw=m.b(0xc0000000+o0+40*q[0],160)
                if raw is None: continue
                P=np.array([struct.unpack_from('>3f',raw,40*j) for j in range(4)],float); S=np.array([scr(p) for p in P])
                if (S[:,3]<=.5).any(): continue
                xy=lambda s:(480+480*s[0]/s[3],360-360*s[1]/s[3]); a0=clip([xy(s) for s in S]); tot['game']+=a0; n+=1
                U=(P[2]-P[1])/2; V_=(P[0]-P[1])/2; c=(P[0]+P[2])/2
                H_=[[half(x) for x in struct.unpack_from('>4H',raw,40*j+20)] for j in range(4)]; u0,v0,g0,k0=H_[1]; cw,ch=H_[2][0]-u0,H_[0][1]-v0; D_=c-cam; z=D_@F3; uf,vf=U@F3,V_@F3; s=abs(uf)+abs(vf); ok=0<cw<=1.01 and 0<ch<=1.01 and fm in (0x86,0x88)
                flat=s<.0498 and z>1; free=raw[38]==0 and z-s>20; R={x:a0 for x in SH[1:]}
                if ok and (flat or free) and a0>0:
                    nx,ny=round(1/cw),round(1/ch); near=lambda x:int(x+.01); a=near(u0*nx)+nx*near(v0*ny); b=near(g0*nx)+nx*near(k0*ny); E=T2n.get((t0,nx,ny))
                    if E:
                        Wu=U-uf/z*D_; Wv=V_-vf/z*D_; a_,b_,d_=Wu@Wu,Wv@Wv,abs(Wu@Wv); h2=a_*b_-d_*d_; MM=(z+s)*(1+2*s/z)*np.sqrt((max(a_,b_)+d_)/h2) if h2>0 else 1e9; r=max(w*ny,h*nx)/min(w*ny,h*nx); mgf=.44*TAN*r*MM; mg=int(min(mgf,1e6))+1
                        pol=lambda p: clip([xy(scr(P[1]+2*U*x+2*V_*y)) for x,y in p]); T=list(map(min,E[0][entry(E[1],a,raw[19])],E[0][entry(E[1],b,raw[19])])); T=[max(0,x-mg)/128 for x in T]
                        if any(T): R['part2']=pol(quad((T[0],T[2],1-T[1],1-T[3])))
                        if mgf<64 and a0>400:
                            five=fm==0x88; g=grid(m,t0,w,h,five,nx,ny,a,float(raw[19]))|grid(m,t0,w,h,five,nx,ny,b,float(raw[19]))
                            # margin measured in 1/128 of the cell -> squares of 1/N
                            e=int(np.ceil(mgf*N/128)); W=widen(g,e,e)
                            R['box']=min(a0,sum(pol(quad(x)) for x in box(W)))
                            for q_ in (2,4,8): R['r%d'%q_]=min(R['box'],sum(map(pol,rects(W,q_))),sum(map(pol,turn(rects(W.T,q_)))))
                            for q_ in (1,2,4): R['t%d'%q_]=min(R['box'],sum(map(pol,slant(W,q_))),sum(map(pol,turn(slant(W.T,q_)))))
                            R['t2/box if small gain']=R['t2'] if R['box']-R['t2']>300 else R['box']
                            big.append((a0,'%x %dx%d'%(t0,nx,ny),a,b,raw[19],raw[38],round(mgf,1),{x:int(R[x]/a0*100) for x in SH[1:9]}))
                for x in SH[1:]: tot[x]+=R[x]; per['%x %dx%d %dx%d'%(t0,w,h,round(1/max(cw,1e-3)),round(1/max(ch,1e-3)))][x]+=R[x]
                per['%x %dx%d %dx%d'%(t0,w,h,round(1/max(cw,1e-3)),round(1/max(ch,1e-3)))]['game']+=a0
        print(rec,n,'sprites',' '.join('%s %.0f k (%.1f%%)'%(x,tot[x]/1e3,100*tot[x]/tot['game']) for x in SH))
        for k,v in sorted(per.items(),key=lambda q:-q[1]['game'])[:16]: print('   %-28s %s'%(k,' '.join('%s %.0fk'%(x,v[x]/1e3) for x in SH)))
        for q in sorted(big,key=lambda q:-q[0])[:24]: print('  ',int(q[0]),*q[1:])
