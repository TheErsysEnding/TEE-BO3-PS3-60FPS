"""t7.py snap [cur] [v=5] [litbin=..]: when may the drawing job use the table? The table is full of 'nothing left'. Only with HEAD = {picture, picture, state 0} and exactly its own camera; in every other case it must draw everything like the game.
Also every other list (stage) of the drawing job in the snapshot: must stay as it is"""
import sys; from h4 import *
A=sys.argv[1:]; opt=dict(a.split('=',1) for a in A if '=' in a); sc=Scene(A[0],'cur' in A); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; V=opt.get('v','5'); LT='lit'+V; NONE=0x20000000|(pool+(TABLE+0x7ffc if V in('5','tall') else NONEP)-0x30000000); rng=random.Random(3)
q=Script(); q.seed(1,0); q.img('lit0',points=PT); q.img(LT,open(opt['litbin'],'rb').read() if 'litbin' in opt else None,points=PT); C=[]; bit=lambda n: bytes(b^(1<<(n&7) if i==n>>3 else 0) for i,b in enumerate(sc.cam))
for h,cam,what in [((pic,pic,0),sc.cam,'USE')]+[((pic,pic,s),sc.cam,'state %d'%s) for s in (1,2,3)]+[((pic,pic-2,0),sc.cam,'camera of the picture before'),((pic-2,pic,0),sc.cam,'list of the picture before'),((pic-2,pic-2,0),sc.cam,'both of the picture before'),((0,0,0),sc.cam,'new map'),((pic+1,pic+1,0),sc.cam,'other picture')]+[((pic,pic,0),bit(n),'camera bit %d different'%n) for n in [0,127,128,255,256,383,384,511,512,520,543,560,575,576,607]+[rng.randrange(608) for _ in range(12)]]: C.append((h,cam,what))
STS=[2,13]
for i,st in enumerate(STS): q.fresh(); q.A(0); sc.lit(q,'lit0',st); q.run(0); q.keep(i); q.chip(i,sc.stream(st))
for h,cam,what in C:
    q.fresh(); sc.limits(q); q.M(pool+HEAD,P32(*h,52,52,0,0,0)); q.M(pool+NONEP,P32(0x20000)); q.fill(pool+TABLE,0x8000,NONE); q.M(pool+TABLE+0x7ffc,P32(0x20000)); q.M(pool+HEAD+0x80,cam); q.A(0); [sc.lit(q,LT,st) for st in STS]; q.run(0); q.keep(4)
    for i,st in enumerate(STS): q.op('f',4,st); q.chip(4,sc.stream(st)); q.compare(i,4); q.op('e',4); q.op('c')
O,t,rc=go(q,sc.regs,'t7'+A[0],dict(SECS=300,SOFT=1),ok=(0,4)); O=[x for x in O if isinstance(x,np.ndarray) and x.shape[1]==4]; assert len(O)==2*len(C),(len(O),len(C)); L=[l for l in t.split('\n') if l.startswith('good') or l.startswith('WRONG')]; bad=0
for i,(h,cam,what) in enumerate(C):
    lost=[int(((M[:,2]<0)&(M[:,0]>=0)).sum()) for M in O[2*i:2*i+2]]; n=[int((M[:,0]>=0).sum()) for M in O[2*i:2*i+2]]; ok=(lost[0]==n[0]-0 or lost[0]>0) if what=='USE' else lost==[0,0]
    if what=='USE' or not ok: print('%-34s figure draws %s, left out %s %s'%(what,n,lost,'' if ok else 'WRONG'))
    bad+=not ok
print(A,'cases',len(C),'wrong',bad,'comparisons good',sum(l.startswith('good') for l in L),'of',2*len(C),'code',rc,t[-200:] if rc else ''); sys.exit(bool(bad or rc))
