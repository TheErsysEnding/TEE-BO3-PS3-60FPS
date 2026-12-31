"""moved.py: do the meshes of the shadow casters move in memory while the game runs? Things (placement + scale + number + content) of the steps 8 and 9 in frame2 and frame3 (same session, 3 minutes apart): same thing, other address?"""
import os,sys,collections,hashlib; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
T={}
for rec in ('frame2','frame3','frame1'):
    m=M(rec); t=collections.defaultdict(set); n=0
    for o in draws(m,(8,9)):
        if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
        g=o.G; iw=g.get(0x181c,0); pw=g.get(0x1680,0)
        if not pw>>31 or g.get(0x1820,0)&15!=1: continue
        I=indices(o)
        if I is None or len(I)<3: continue
        I=np.asarray(I).reshape(-1); lo,hi=int(I.min()),int(I.max()); p0=0x30000000+(pw&0x7fffffff); a=m.arr(p0+8*lo,8*(hi-lo+1),np.uint8)
        if a is None: continue
        c=hashlib.md5(I.astype('>u2').tobytes()+a.tobytes()).digest(); i0=(iw&0x7fffffff)+2*o.R[0][0]
        t[(o.C[392].tobytes(),o.C[376:380].tobytes(),len(I),c)].add((i0,pw&0x7fffffff)); n+=1
    T[rec]=t; print(rec,n,'draws',len(t),'things')
for a,b in (('frame2','frame3'),('frame1','frame2')):
    x,y=T[a],T[b]; both=set(x)&set(y); mv=[k for k in both if x[k]!=y[k]]; print(a,b,'things in both',len(both),'with another address:',len(mv),'only in the first',len(set(x)-set(y)),'only in the second',len(set(y)-set(x)))
    for k in mv[:12]: print('   n',k[2],['%x/%x'%z for z in x[k]],'->',['%x/%x'%z for z in y[k]])
    # same placement, other content = level of detail or another mesh
    px=collections.defaultdict(set); py=collections.defaultdict(set)
    for k in set(x)-set(y): px[k[:2]].add((k[2],tuple(sorted(x[k]))))
    for k in set(y)-set(x): py[k[:2]].add((k[2],tuple(sorted(y[k]))))
    z=set(px)&set(py); print('   same placement and scale, other mesh:',len(z)); [print('      ',sorted(px[k])[:2],'->',sorted(py[k])[:2]) for k in list(z)[:8]]
