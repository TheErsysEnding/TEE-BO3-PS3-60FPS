"""mapdiff2.py: where do the lamp maps of frame1 and frame2 differ, and which draws are different there (placement, bones, or only in one of them)?"""
import os,sys,collections,hashlib; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
Z={}; T={}
for rec in ('frame1','frame2'):
    m=M(rec); Z[rec]=m.arr(0xc17b0000,1024*1024,'>u4').reshape(1024,1024).astype(np.int64)>>8; K=collections.defaultdict(list); lamp=-1; last=None
    for o in draws(m,(9,)):
        if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
        g=o.G; n=sum(c for f,c in o.R); vp=(g.get(0xa00,0),g.get(0xa04,0),g.get(0x210,0),g.get(0x194,0)); mat=o.C[372:376].tobytes()
        if (mat,vp)!=last: lamp+=1; last=(mat,vp); print(rec,'lamp',lamp,'viewport %x %x offset %x %x'%vp)
        I=indices(o); lo,hi=int(I.min()),int(I.max()); pw=g.get(0x1680,0); a=m.arr((0x30000000 if pw>>31 else 0xc0000000)+(pw&0x7fffffff)+8*lo,8*(hi-lo+1),np.uint8)
        c=hashlib.md5(np.asarray(I-lo).astype('>u2').tobytes()+(a.tobytes() if a is not None else b'')).hexdigest()[:10]
        K[(lamp,c,n)].append((o.C[376:380].copy(),o.C[392].copy(),o.vp,o.C[372:376].copy(),(g.get(0x181c,0)&0x7fffffff)+2*o.R[0][0]))
    T[rec]=K
d=Z['frame1']-Z['frame2']
for j in (0,1):
    for i in (0,1):
        q=d[j*512:j*512+512,i*512:i*512+512]; y,x=np.nonzero(q)
        if len(y): print('part',(j,i),'%d values, box x %d..%d y %d..%d, difference max %d'%(len(y),x.min(),x.max(),y.min(),y.max(),np.abs(q).max()),collections.Counter(np.abs(q[q!=0]).tolist()).most_common(4))
a,b=T['frame1'],T['frame2']; F=lambda x: np.frombuffer(np.asarray(x).astype('>u4').tobytes(),'>f4')
print('draws only in one:',[(k,len(v)) for k,v in a.items() if k not in b][:12],[(k,len(v)) for k,v in b.items() if k not in a][:12])
n=0
for k in a:
    if k not in b: continue
    for u,v in zip(a[k],b[k]):
        e=float(np.abs(F(u[0])-F(v[0])).max()); e2=float(np.abs(F(u[3])-F(v[3])).max())
        if e or e2 or (u[1]!=v[1]).any():
            n+=1
            if n<=30: print(k,'placement differs by %.3g, lamp matrix by %.3g'%(e,e2),'index',hex(u[4]),hex(v[4]),F(u[0]).reshape(4,4)[3][:3] if n<4 else '',F(v[0]).reshape(4,4)[3][:3] if n<4 else '')
print(n,'draws with other placement')
