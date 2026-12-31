"""boxq.py rec stat.json depth.raw [grow]: would a box around every model, tested against the finished depth pass, say "hidden"?
Boxes in model space (smallest and largest corner of all vertices of the object's draws), enlarged by grow units on every side.
Compares with the truth of the simulator (visible pixels of the lit draws) and prints the vertex work that could be left out."""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from hid import *
VPW=(960,720)
def zc(z):
    z=np.maximum(z,0).astype(np.float32); return np.minimum(z.view(np.uint32)>>7,0xffffff)
def boxz(MVP,lo,hi,sc,of,rect=None):
    """returns (x0,y0,x1,y1,hit,zentry) or None (crosses the near plane): entry depth of the box at every pixel centre of its rectangle"""
    c=np.array([[x,y,z,1] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])],np.float64)@MVP
    if (c[:,3]<=1e-3).any() or (c[:,2]>c[:,3]).any(): return None
    X=c[:,0]/c[:,3]*sc[0]+of[0]; Y=c[:,1]/c[:,3]*sc[1]+of[1]
    x0=max(int(np.floor(X.min()-.5)),0); x1=min(int(np.ceil(X.max()+.5)),VPW[0]); y0=max(int(np.floor(Y.min()-.5)),0); y1=min(int(np.ceil(Y.max()+.5)),VPW[1])
    if x0>=x1 or y0>=y1: return (0,0,0,0,None,None)
    I=np.linalg.inv(MVP)                      # row vectors: p_obj = clip @ I
    PX,PY=np.meshgrid((np.arange(x0,x1)+.5-of[0])/sc[0],(np.arange(y0,y1)+.5-of[1])/sc[1])
    ent=np.full(PX.shape,np.inf); ext=np.full(PX.shape,-np.inf)
    for ax in range(3):
        for sgn,v in ((-1,lo[ax]),(1,hi[ax])):
            pl=np.zeros(4); pl[ax]=sgn; pl[3]=-sgn*v    # inside: pl.p <= 0
            q=I@pl                                      # plane in clip space: q.clip <= 0  (clip = (x w, y w, z w, w), w > 0)
            a=q[0]*PX+q[1]*PY+q[3]; b=q[2]              # a + b*z <= 0
            if abs(b)<1e-300: ent=np.where(a>0,-np.inf,ent); continue
            z=-a/b
            if b>0: ent=np.minimum(ent,z)               # z <= limit: reversed depth, the bigger the nearer
            else: ext=np.maximum(ext,z)
    return x0,y0,x1,y1,ent>=ext,ent
def objbox(ds,grow):
    lo=np.full(3,np.inf); hi=np.full(3,-np.inf)
    for d in ds:
        I=sm.indices(d)
        if I is None: return None
        v=sm.attr(d,0,np.unique(I))
        if v is None: return None
        c=f32(d.C[392]); p=v[:,:3]*c[3]+c[:3]; lo=np.minimum(lo,p.min(0)); hi=np.maximum(hi,p.max(0))
    return lo-grow,hi+grow
def mvp(d): return f32(d.C[376:380]).astype(np.float64)@f32(d.C[372:376]).astype(np.float64)
if __name__=='__main__':
    rec,js,raw=sys.argv[1:4]; grow=float(sys.argv[4]) if len(sys.argv)>4 else .5
    m,L,eye=table(rec,js); Z=np.fromfile(raw,'>u4').reshape(720,960); S=Z&255; Z=Z>>8
    G=collections.defaultdict(list)
    for d in L:
        if d.step==12 and d.k in('SMOD','MODEL'): G[(d.k,d.obj)].append(d)
    e=next(iter(G.values()))[0].G; print({hex(k):hex(e.get(k,0)) for k in (0xa28,0xa38,0x394,0x398)})
    sc=(480,-360,1); of=(480,360,0); H={}; area=0; n=collections.Counter(); pix=collections.Counter()
    for k,ds in G.items():
        b=objbox(ds,grow)
        if b is None: H[k]=None; n[k[0],'no data']+=1; continue
        r=boxz(mvp(ds[0]),b[0],b[1],sc,of)
        if r is None: H[k]=False; n[k[0],'near plane']+=1; continue
        x0,y0,x1,y1,hit,ent=r
        if hit is None: H[k]=True; n[k[0],'outside']+=1; continue
        ok=hit&(S[y0:y1,x0:x1]!=0x80); vis=ok&(zc(ent)>=Z[y0:y1,x0:x1]); H[k]=not vis.any(); n[k[0],'hidden' if H[k] else 'visible']+=1; pix[k[0],'box pixels']+=int(hit.sum()); pix[k[0],'box pixels passed']+=int(vis.sum())
    print(dict(n)); print(dict(pix))
    W=lambda d: d.t['vp24']*d.t['vpinst']/4e6
    for st,k in ((15,'MODEL'),(16,'SMOD')):
        T=[d for d in L if d.step==st and d.k==k and d.t and not d.t['skipped']]; O=collections.defaultdict(list); [O[d.obj].append(d) for d in T]
        hid={o:H.get((k,o)) for o in O}; bad=[(o,sum(d.t['visible'] for d in O[o])) for o in O if hid[o] and any(d.t['visible'] for d in O[o])]
        print('step',st,k,'drawn %d (%.3f ms), objects %d | truth: draws without a visible pixel %d (%.3f ms), of wholly hidden objects %d (%.3f ms) | box says hidden: objects %d draws %d (%.3f ms) | no box %d (%.3f ms) | WRONG %s'%(len(T),sum(map(W,T)),len(O),
          sum(d.t['visible']==0 for d in T),sum(W(d) for d in T if d.t['visible']==0),sum(len(v) for v in O.values() if not sum(d.t['visible'] for d in v)),sum(W(d) for v in O.values() if not sum(x.t['visible'] for x in v) for d in v),
          sum(1 for o in O if hid[o]),sum(len(O[o]) for o in O if hid[o]),sum(W(d) for o in O if hid[o] for d in O[o]),sum(1 for o in O if hid[o] is None),sum(W(d) for o in O if hid[o] is None for d in O[o]),bad))
