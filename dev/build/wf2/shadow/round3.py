"""round.py rec...: which way does the vertex unit of the real chip round? The sun maps in the recorded chip memory are compared with my own drawing of the same commands, the corners calculated with six models
(first letter: product to nearest N, cut off T, fused F; second letter: sum to nearest N, cut off T), once for the matrix of the thing only and once for both matrices. Counted: texels whose 24 bits are the same, only where a triangle of the nine instruction program is in front"""
import sys, re; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import numba as nb
src=open('@BO3@/build/wf2/shadow/edge3.py',encoding='utf8').read(); a=src.index('@nb.njit'); b=src.index('for rec in sys.argv'); exec(src[a:b].replace('cache=True','cache=False'))
def rn(x): return x.astype(np.float32)
def rt(x):
    f=x.astype(np.float32); big=np.abs(f.astype(np.float64))>np.abs(x); f[big]=np.nextafter(f[big],np.float32(0)); return f
def add(S,p,z):
    """sum of two single numbers given as doubles: N nearest, T cut off, digit g: the smaller one is first cut to the grid of the larger one with g more bits (sum unit without a sticky bit), then cut off"""
    if S=='N': return rn(p+z)
    if S=='T': return rt(p+z)
    if S[0]=='r': g=int(S[1:]); s=np.abs(p)>=np.abs(z); a=np.where(s,p,z); b=np.where(s,z,p); e=np.frexp(a)[1]; u=np.ldexp(1.,e-24-g); b=np.trunc(b/u)*u; return rn(a+b)
    if S[0]=='f': g=int(S[1:]); s=np.abs(p)>=np.abs(z); a=np.where(s,p,z); b=np.where(s,z,p); e=np.frexp(a)[1]; u=np.ldexp(1.,e-24-g); b=np.floor(b/u)*u; return rt(a+b)          # cut as a two's complement number
    g=int(S); s=np.abs(p)>=np.abs(z); a=np.where(s,p,z); b=np.where(s,z,p); e=np.frexp(a)[1]; u=np.ldexp(1.,e-24-g); b=np.trunc(b/u)*u; return rt(a+b)
def mad(P,S,x,y,z=None):
    p=x.astype(np.float64)*y.astype(np.float64)
    if P!='F': p=(rn if P=='N' else rt)(p).astype(np.float64)
    elif z is None: return (rn if S=='N' else rt)(p)
    if z is None: return p.astype(np.float32)
    return add(S,p,z.astype(np.float64))
def wplace(m,v,c):
    P,S=m[0],m[1:]; R=np.stack([mad(P,S,v[:,i],np.full(len(v),c[392,3],np.float32),np.full(len(v),c[392,i],np.float32)) for i in range(3)],1); f=lambda x: np.broadcast_to(x[None,:3],(len(v),3))
    q=mad(P,S,R[:,1:2]*np.ones((1,3),np.float32),f(c[377])); q=mad(P,S,R[:,0:1]*np.ones((1,3),np.float32),f(c[376]),q); q=mad(P,S,R[:,2:3]*np.ones((1,3),np.float32),f(c[378]),q)
    return add(S,f(c[379]).astype(np.float64),q.astype(np.float64))
def cplace(m,W,M_):
    P,S=m[0],m[1:]; o=np.ones((1,4),np.float32); f=lambda x: np.broadcast_to(x[None],(len(W),4)); q=mad(P,S,W[:,1:2]*o,f(M_[1])); q=mad(P,S,W[:,0:1]*o,f(M_[0]),q); q=mad(P,S,W[:,2:3]*o,f(M_[2]),q); return add(S,q.astype(np.float64),f(M_[3]).astype(np.float64))
MOD=sys.argv[1].split(',')
if __name__=='__main__':
    for rec in sys.argv[2:]:
        m=M(rec); G=[]; FIT=[]; k=-1
        for o in draws(m,(8,)):
            if isinstance(o,tuple): continue
            if not o.prim: k+=1; continue
            I=indices(o)
            if I is None: continue
            u,inv=np.unique(I,return_inverse=True); nine=not skinned(o) and o.vp not in(0x31ba12f0,0x31bd6690); c=np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').astype(np.float32).reshape(512,4); V=vpm(o); g=o.G; T=inv.reshape(-1,3).astype(np.int64); X=[]
            if nine:
                v=attr(o,0,u)
                if v is None: continue
                nine=np.any(c[376,:3]) and len(v) and not (f32(g[0xa78])==9e9)
                W={q:wplace(q,v,c) for q in MOD}; X=[cplace('N1',W[q],V) for q in MOD]+[cplace(q,W[q],V) for q in MOD]
            else:
                W=world(o,u)
                if W is None: continue
                X=[clip(o,W)]*(2*len(MOD))
            sc=lambda P:(P[:,0].astype(np.float64)*f32(g[0xa30])+f32(g[0xa20]),P[:,1].astype(np.float64)*f32(g[0xa34])+f32(g[0xa24]),P[:,2].astype(np.float64))
            G.append((k,[sc(P) for P in X],T,1 if g.get(0x183c) else 0,f32(g[0xa78]),f32(g[0xa7c]),nine,o.vp))
        print(rec,len(G),'draws, programs',{hex(v):sum(1 for g in G if g[7]==v) for v in set(g[7] for g in G)})
        for k in (0,1):
            n=1024; r=m.arr(0xc0000000+0x1bb0000+k*1024*4096,n*n,'>u4').reshape(n,n)>>8; R=[]
            for q in range(2*len(MOD)):
                Zb=np.zeros((n,n)); Id=np.full((n,n),-1,np.int32)
                for i,(kk,X,T,cu,pf,pu,nine,vp) in enumerate(G):
                    if kk==k: tris2(*X[q],T,4096.,Zb,Id,i,n,n,cu,pf,pu)
                if q==0: ok=np.array([g[6] for g in G]+[False],bool)[Id]
                FIT.append((k,q,Zb[ok].copy(),r[ok].astype(np.int64)));
                if q==0: base=(Zb.astype(np.float32).view(np.uint32)>>7).astype(np.int64)
                elif q<len(MOD): e=(Zb.astype(np.float32).view(np.uint32)>>7).astype(np.int64)-base; print('   world',MOD[q],'against',MOD[0],': texels of the whole map that differ',int((e!=0).sum()),'by one step',int((abs(e)==1).sum()),'by more',int((abs(e)>1).sum()),'largest',int(abs(e).max()))
                
                z=Zb.astype(np.float32).view(np.uint32)>>7; d=z.astype(np.int64)-r.astype(np.int64); s=ok&(np.abs(d)<=64); R.append((int((d[ok]==0).sum()),int((d[s]==1).sum()),int((d[s]==-1).sum()),int((np.abs(d[ok])>64).sum())))
            print('map',k,int(ok.sum()),'texels of such things'); [print('   ',('matrix of the thing ' if q<len(MOD) else 'both matrices       ')+MOD[q%len(MOD)],'same %d  +1 %d  -1 %d  far off %d'%R[q]) for q in range(2*len(MOD))]
        for k in (0,1):
            for q in range(0,len(MOD)):
                z,c=[(a,b) for kk,qq,a,b in FIT if (kk,qq)==(k,q)][0]; best=[]
                for kind in ('absolute','relative'):
                    for b in np.arange(-3,3.01,.125):
                        y=(z+b*2**-24) if kind=='absolute' else z*(1+b*2**-24); v=y.astype(np.float32); big=v>y; v[big]=np.nextafter(v[big],np.float32(0)); d=(np.maximum(v,0).view(np.uint32)>>7).astype(np.int64)-c; best.append((int((d==0).sum()),kind,float(b),int((d==1).sum()),int((d==-1).sum())))
                best.sort(reverse=True); print('map',k,'world '+MOD[q]+', camera N1','best with a shift:',best[:2],'| without:',[x for x in best if x[2]==0][:1], 'of',len(c))
            z=[a for kk,qq,a,b in FIT if (kk,qq)==(k,len(MOD))][0]; print('   depth values: 5 %.4f 50 %.4f 95 %.4f'%tuple(np.percentile(z,[5,50,95])))
