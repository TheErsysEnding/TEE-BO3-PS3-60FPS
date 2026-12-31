"""cover.py rec [map]: how many casters of a sun map are hidden behind WORLD surfaces only (static, no other level of detail, always drawn)? exact samples of the draw / boxes of the surface / boxes of the whole instance
and how many can never touch a sample (footprint of the box holds no texel centre)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; from ras import *
import collections, pickle
rec=sys.argv[1]; MK=int(sys.argv[2]) if len(sys.argv)>2 else 1; D_='@BO3@/build/wf2/shadow/'; m=M(rec); R=pickle.load(open(D_+rec+'_draws.pkl','rb')); O=[o for o in draws(m,(8,9)) if not isinstance(o,tuple) and o.prim]; assert len(O)==len(R)
Z0=np.load(D_+rec+'_maps.npz')['z%d'%MK]; H,Wd=Z0.shape; zb=np.zeros((H,Wd),np.float64); ib=np.full((H,Wd),-1,np.int32); tb=np.full((H,Wd),-1,np.int32); G=[]
def prep(o):
    I=indices(o)
    if I is None: return None
    u,inv=np.unique(I,return_inverse=True); W=world(o,u)
    if W is None: return None
    P=clip(o,W); g=o.G; w=P[:,3].astype(np.float64); return (P[:,0]/w*f32(g[0xa30])+f32(g[0xa20])).astype(np.float64),(P[:,1]/w*f32(g[0xa34])+f32(g[0xa24])).astype(np.float64),(P[:,2]/w).astype(np.float64),inv.reshape(-1,3)
def run(o,q,z,i,t,n):
    c=np.zeros(8,np.int64); g=o.G; tris(q[0],q[1],q[2],q[3],z,i,n,Wd,H,1 if g.get(0x183c) else 0,f32(g[0xa78]),f32(g[0xa7c]),c,t,0,0.,1.); return c
L=[(n,o,r) for n,(o,r) in enumerate(zip(O,R)) if r['map']==MK]; Q={}
for n,o,r in L:
    if r['kind']=='world':
        q=prep(o)
        if q is not None: Q[n]=q; run(o,q,zb,ib,tb,n)
own=np.bincount(ib[ib>=0].ravel(),minlength=len(R)); S=collections.Counter(); T=collections.Counter()
def add(k,r): S[k]+=1; T[k]+=r['idx']//3
# integral image is not possible for a minimum: small footprints are read directly
def boxtest(x0,y0,x1,y1,zmax):
    ix0=max(int(np.ceil(x0-.5)),0); iy0=max(int(np.ceil(y0-.5)),0); ix1=min(int(np.floor(x1-.5)),Wd-1); iy1=min(int(np.floor(y1-.5)),H-1)
    if ix0>ix1 or iy0>iy1: return 'no sample'
    return 'covered' if (zb[iy0:iy1+1,ix0:ix1+1]>zmax).all() else 'open'
inst=collections.OrderedDict()
for n,o,r in L:
    k=r['kind']; add(k,r)
    if k=='world' and n in Q: add('world: owns nothing among the world surfaces',r) if not own[n] else None
    if k=='model':
        q=prep(o)
        if q is None: continue
        z=zb.copy() if 0 else zb; c=np.zeros(8,np.int64); i2=ib.copy() if 0 else None
        # exact: would the draw win a texel against the world alone?
        x0,y0,x1,y1=q[0].min(),q[1].min(),q[0].max(),q[1].max(); a0,b0,a1,b1=max(int(x0)-1,0),max(int(y0)-1,0),min(int(x1)+2,Wd),min(int(y1)+2,H)
        if a0>=a1 or b0>=b1: add('model exact: outside',r); continue
        zz=zb[b0:b1,a0:a1].copy(); g=o.G; tris(q[0]-a0,q[1]-b0,q[2],q[3],zz,np.zeros(zz.shape,np.int32),1,a1-a0,b1-b0,1 if g.get(0x183c) else 0,f32(g[0xa78]),f32(g[0xa7c]),c,np.zeros(zz.shape,np.int32),0,0.,1.)
        add('model exact: '+('no sample' if c[3]==0 else 'hidden behind the world' if c[4]==0 else 'needed'),r)
        # slope offset: at most pf*max slope; taken from the largest depth of the draw plus a margin of the offset at 45 degrees
        mg=float(q[2].max()); add('model box of the surface: '+boxtest(x0-.07,y0-.07,x1+.07,y1+.07,mg+1e-5),r)
        kk=o.C[376:380].tobytes(); e=inst.setdefault(kk,[x0,y0,x1,y1,mg,[]]); e[0]=min(e[0],x0); e[1]=min(e[1],y0); e[2]=max(e[2],x1); e[3]=max(e[3],y1); e[4]=max(e[4],mg); e[5].append(r)
for e in inst.values():
    k=boxtest(e[0]-.07,e[1]-.07,e[2]+.07,e[3]+.07,e[4]+1e-5)
    for r in e[5]: add('model box of the instance: '+k,r)
print(rec,'map',MK,len(L),'draws',sum(r['idx'] for _,_,r in L)//3,'triangles; polygon offset',f32(L[0][1].G[0xa78]),f32(L[0][1].G[0xa7c]))
for k in sorted(S): print('  %-55s %5d draws %7d triangles'%(k,S[k],T[k]))
print('instances',len(inst))
