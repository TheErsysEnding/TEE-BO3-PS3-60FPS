"""samekey.py: can two different things have the same key? All draws of the steps 8 and 9 of three recordings (frame2 and frame3: the same session, 3 minutes apart, the game loads models into the same memory in between):
weak key = index address, number, corner address; strong = weak + scale and offset + placement + program (+ in the job: number of corners, map, culling). Content = the bytes of the indices and of the corners they use"""
import os,sys,collections,hashlib; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
T={}
for rec in ('frame1','frame2','frame3'):
    m=M(rec); weak=collections.defaultdict(set); strong=collections.defaultdict(set); n=0
    for o in draws(m,(8,9)):
        if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
        g=o.G; iw=g.get(0x181c,0); pw=g.get(0x1680,0)
        if not pw>>31 or g.get(0x1820,0)&15!=1: continue
        I=indices(o)
        if I is None or len(I)<3: continue
        I=np.asarray(I).reshape(-1); lo,hi=int(I.min()),int(I.max()); p0=0x30000000+(pw&0x7fffffff); a=m.arr(p0+8*lo,8*(hi-lo+1),np.uint8)
        if a is None: continue
        c=hashlib.md5(I.astype('>u2').tobytes()+a.tobytes()).digest(); i0=(iw&0x7fffffff)+2*o.R[0][0]; k=(i0,len(I),pw); weak[k].add(c); strong[k+(o.C[392].tobytes(),o.C[376:380].tobytes(),o.vp)].add(c); n+=1
    T[rec]=(weak,strong); print(rec,n,'draws,',len(weak),'weak keys,',len(strong),'strong keys; more than one content inside of the picture:',sum(len(v)>1 for v in weak.values()))
for a,b in (('frame2','frame3'),('frame1','frame2'),('frame1','frame3')):
    for i,nm in ((0,'weak'),(1,'strong')):
        x,y=T[a][i],T[b][i]; c=set(x)&set(y); print(a,b,nm,'keys in both:',len(c),' with another content:',sum(x[k]!=y[k] for k in c))
