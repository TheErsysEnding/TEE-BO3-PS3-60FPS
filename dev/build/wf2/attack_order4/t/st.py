import sys,re,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name,cur in (('r20',0),('fire',0)):
    for st in (2,13):
        sc=Scene(name,cur); q=Script(); q.seed(1,0); q.img('lit0',points=PT); q.A(0); sc.lit(q,'lit0',st); q.run(0); O,t,rc=go(q,sc.regs,'st',dict(STATE=1)); L=[l for l in t.split('\n') if l.startswith('STATE')]; c=collections.Counter(' '.join(l.split()[2:-2]) for l in L); print(name,st,len(L)); [print('  ',n,k) for k,n in c.most_common(12)]
