"""t9.py snap [cur] [v=5] [n=6]: does anything in the rest of the picture rely on state that the draws of figures leave behind? Lists 13 and 2 are made by the game's job and by the new one (table: everything 'nothing left', then random halves),
then the recorded commands behind the list run over both end states"""
import sys; from h4 import *
A=sys.argv[1:]; opt=dict(a.split('=',1) for a in A if '=' in a); sc=Scene(A[0],'cur' in A); m=sc.m; fd,pool,pic=sc.fd,sc.pool,sc.pic; V=opt.get('v','5'); LT='lit'+V; NONE=0x20000000|(pool+(TABLE+0x7ffc if V in('5','tall') else NONEP)-0x30000000); rng=random.Random(int(opt.get('seed','1'))); STS=[13,2]
head={st:m.u(sc.rec(st))-0x30000000|0x20000000 for st in STS}; w=m.arr(0x30000000,0x100000//4); at={st:[0x30000000+4*int(i) for i in np.flatnonzero(w==head[st])] for st in STS}; print('main stream enters the lists at',{k:['%x'%x for x in v] for k,v in at.items()})
q=Script(); q.seed(1,0); [q.img(k,points=PT) for k in ('lit0',LT)]
for i,st in enumerate(STS): q.fresh(); q.A(0); sc.lit(q,'lit0',st); q.run(0); q.keep(i); q.chip(i,sc.stream(st))
for t in range(int(opt.get('n','6'))):
    T=np.full(8192,0x20000,'>u4'); sl=sorted({e[0]>>5 for e in sc.E}); 
    for s in sl:
        if t==0 or rng.random()<.5: T[s]=NONE
    q.fresh(); sc.limits(q); q.M(pool+HEAD,P32(pic,pic,0,52,52,0,0,0)); q.M(pool+NONEP,P32(0x20000)); q.M(pool+HEAD+0x80,sc.cam); q.M(pool+TABLE,T.tobytes()); q.A(0); [sc.lit(q,LT,st) for st in STS]; q.run(0); q.keep(4)
    for i,st in enumerate(STS): q.op('f',4,st); q.chip(4+i,sc.stream(st)) if i==0 else None; q.op('f',4,st) if i else None; q.chip(4+i,sc.stream(st)) if i else None
    q.fresh()
    for i,st in enumerate(STS):
        for a in at[st]: q.rest(i,4+i,a+4,at[13][0] and 0x30000000+(head[13]&0x1ffffffc),20000,pool+ROOM,pool+0x400000)
    [q.op('e',4+i) for i in range(2)]
O,t,rc=go(q,sc.regs,'t9'+A[0],dict(SECS=300,SOFT=1),ok=(0,4)); print('\n'.join(l[:330] for l in t.split('\n') if l.strip())[:int(opt.get('show','6000'))]); print('result',rc)
