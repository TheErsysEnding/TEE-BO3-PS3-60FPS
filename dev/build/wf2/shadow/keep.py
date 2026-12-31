"""keep.py rec...: lamp lists (types 25..28) of successive pictures inside one recording: which draws are different, and do those lie outside of the lamp's volume (then the cull part drops them and the lists become equal)?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
from collections import Counter
def ldraws(m,b):
    """draws of one list alone: list of (words of this draw since the last one, D)"""
    st={'G':{}, }; G={}; C=np.zeros((512,4),np.uint32); ld=0; O=[]; cur=None; vp=0; lastcall=0; W=[]; a=b+0x80; stop=(b+0x10,b+0x14); ret=[]
    for n in range(400000):
        w=m.u(a)
        if w is None: return O,'missing %x'%a
        if w&0xe0000003==0x20000000:
            t=m.base+(w&0x1ffffffc)
            if t in stop or t==a: return O,'end'
            a=t; continue
        if w&3==2: ret.append(a+4); lastcall=m.base+(w&0x1ffffffc); W.append(('call',lastcall)); a=lastcall; continue
        if w==0x20000: a=ret.pop(); continue
        c=w>>18&0x7ff; me=w&0xfffc
        if not c: a+=4; continue
        V=[m.u(a+4+4*i) for i in range(c)]; ni=bool(w&0x40000000)
        if not ret: W.append((me,)+tuple(V))
        if me==0x1efc:
            p=V[0]; C.reshape(-1)[4*p:4*p+len(V)-1]=V[1:]
        else:
            for i,v in enumerate(V):
                x=me if ni else me+4*i
                if x==0x1808:
                    if v: cur=D(); cur.prim=v; cur.R=[]; cur.idx=True; cur.addr=a
                    elif cur is not None: cur.G=dict(G); cur.C=C.copy(); cur.vp=vp; cur.m=m; cur.W=W; W=[]; O.append(cur); cur=None
                elif x==0x1824: cur.R.append((v&0xffffff,(v>>24)+1))
                elif x==0x1814: cur.R.append((v&0xffffff,(v>>24)+1)); cur.idx=False
                elif 0xb80<=x<0xc00: vp=lastcall
                else: G[x]=v
        a+=4+4*c
    return O,'too long'
def pl(v): c=[v[:,i] for i in range(4)]; return np.array([c[3]+c[0],c[3]-c[0],c[3]+c[1],c[3]-c[1],c[2],c[3]-c[2]])
def cube(d):
    """outside of one plane with the cube of c392 (what the SPE can test)"""
    c=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float64).reshape(512,4)
    if skinned(d): return False
    P=pl(c[372:376]); s=c[392,3]*32768; o=c[392,:3]; ce=o[0]*c[376,:3]+o[1]*c[377,:3]+o[2]*c[378,:3]+c[379,:3]; A=np.abs(P[:,:3]@c[376:379,:3].T).sum(1)*s; return bool((P[:,:3]@ce+P[:,3]+A<0).any())
def exact(d):
    I=indices(d)
    if I is None: return None
    W=world(d,np.unique(I))
    if W is None: return None
    P=pl(vpm(d).astype(np.float64)); return bool((W.astype(np.float64)@P[:,:3].T+P[:,3]<0).all(0).any())
if __name__=='__main__':
    for rec in sys.argv[1:]:
        m=M(rec); H={}
        for b in range(0x38000000,0x39300000,0x100):
            u=m.u(b)
            if u is not None and u>>29==1 and u&3==0 and m.u(b+16)==0x1002 and ((u&0x1ffffffc)-(b-0x30000000)==0x80 or m.u(b+0x80)==0): H.setdefault(m.u(b+12),[]).append(b)
        K=sorted(k for k in H if len(H[k])>=6); print('==',rec,[hex(k) for k in K],[len(H[k]) for k in K])
        for A,B in zip(K,K[1:]):
            for q in range(2,6):
                x,e1=ldraws(m,H[A][q]); y,e2=ldraws(m,H[B][q]); n=len(x); t='lamp %d: draws %d / %d %s %s'%(q-2,len(x),len(y),e1,e2); dd=[i for i,(u,v) in enumerate(zip(x,y)) if u.W!=v.W] if len(x)==len(y) else None
                if dd is None: print(t); continue
                o=[]
                for i in dd: o.append((i,'skin' if skinned(y[i]) else 'rigid','cube out' if cube(y[i]) else 'exact out' if exact(y[i]) else 'inside',sum(r[1] for r in y[i].R)//3))
                kx=[u.W for u in x if not cube(u)]; ky=[u.W for u in y if not cube(u)]; first=[] if not dd else [p for p,q_ in zip(x[dd[0]].W,y[dd[0]].W) if p!=q_][:2]
                print(t,'| different',len(dd),Counter(v[1:3] for v in o),'| left after the cube test',len(kx),len(ky),'equal' if kx==ky else 'different %d'%sum(p!=q_ for p,q_ in zip(kx,ky)),'| first draw',dd[:1],[(('%x'%p[0]) if isinstance(p[0],int) else p[0],'%x'%p[1]) for p in first])
