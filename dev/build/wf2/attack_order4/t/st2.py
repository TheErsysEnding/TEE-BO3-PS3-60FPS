import sys,re,collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
sc=Scene('r20',0); m=sc.m
for a in (0x13baae0,0x13bac00): print('%x'%a,['%08x'%m.u(a+4*i) for i in range(-4,8)])
for c in (None,1):
    q=Script(); q.seed(1,0); q.img('lit0',points=PT)
    if c is not None: q.M(0x13baae0,P32(m.u(0x13baae0)&~0xc000|c<<14))
    q.A(0); sc.lit(q,'lit0',2); q.run(0); O,t,rc=go(q,sc.regs,'st',dict(STATE=1)); L=[l for l in t.split('\n') if l.startswith('STATE')]; print(c,[l[:120] for l in L if '013baae0' in l][:6])
