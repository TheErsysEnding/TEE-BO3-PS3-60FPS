import os,sys; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
a=M('frame1'); b=M('frame2')
for (i1,p1),(i2,p2),n in (((164518444,164519536),(163841900,163842992),36),((163576936,163581024),(164490392,164494480),672),((164618640,164619888),(164378496,164379744),144)):
    x=a.arr(0x30000000+i1,n,'>u2'); y=b.arr(0x30000000+i2,n,'>u2'); print('indices same',(x==y).all(),x[:12],y[:12]); u=int(max(x.max(),y.max()))+1
    P=a.arr(0x30000000+p1,4*u,'>i2').reshape(-1,4); Q=b.arr(0x30000000+p2,4*u,'>i2').reshape(-1,4); d=(P!=Q); print('corners',u,'different per component',d.sum(0)); k=np.flatnonzero(d.any(1))[:4]; print(P[k],Q[k])
# which regions hold meshes of the shadow lists: histogram of the index addresses per MB
import collections
for m,nm in ((a,'frame1'),(b,'frame2')):
    H=collections.Counter()
    for o in draws(m,(8,9)):
        if isinstance(o,tuple) or not o.prim: continue
        g=o.G; H[(g.get(0x1680,0)>>31,(g.get(0x1680,0)&0x7fffffff)>>20, '%x'%o.vp)]+=1
    R=collections.defaultdict(int)
    for (k,mb,vp),v in H.items(): R[(k,mb)]+=v
    print(nm,' '.join('%s%x:%d'%('m' if k else 'v',mb,v) for (k,mb),v in sorted(R.items())))
    V=collections.Counter()
    for (k,mb,vp),v in H.items(): V[(vp,k)]+=v
    print('   programs',V.most_common(20))
