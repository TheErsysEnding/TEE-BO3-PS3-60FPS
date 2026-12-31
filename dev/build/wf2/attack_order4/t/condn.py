import sys,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name,cur in (('r20',0),('fire',0)):
    sc=Scene(name,cur)
    for P in ('lit0','lit5'):
        q=Script(); q.seed(1,0); q.img(P); q.fresh(); sc.limits(q); q.fill(sc.pool+0x200000,0x100000,0); q.M(sc.fd+0xda268,P32(0x200000)); q.A(0); sc.lit(q,P,2); q.run(0); q.D(sc.pool+0x200000,0x100000); q.D(sc.m.u(sc.rec(2)),0x4000); O,t,rc=go(q,sc.regs,'condn'); w=np.concatenate([np.frombuffer(x,'>u4') for x in O[:2]]); i=np.flatnonzero(w[:-1]==0x41e98); print(name,P,'condition commands',len(i),collections.Counter(['%08x'%x if x>>24!=2 else '02xxxxxx' for x in w[i+1]]).most_common(5))
