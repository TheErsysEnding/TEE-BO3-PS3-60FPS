import sys,re,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name,cur in (('r20',0),('fire',1)):
    for st in (2,13):
        sc=Scene(name,cur); q=Script(); q.seed(1,0); q.img('lit0',points=PT); q.A(0); sc.lit(q,'lit0',st); q.run(0); O,t,rc=go(q,sc.regs,'st',dict(STATE=1)); L=[l.split() for l in t.split('\n') if l.startswith('STATE')]; c=collections.Counter((w[11],w[4],w[5]) for w in L); print(name,cur,st,len(L),[('%s %s %s memory %08x %08x'%(*k,sc.m.u(int(k[0],16)),sc.m.u(int(k[0],16)+4)),n) for k,n in c.most_common(30)][:4]); print(' '.join('%s:%d'%(k[0],n) for k,n in c.most_common(40)))
