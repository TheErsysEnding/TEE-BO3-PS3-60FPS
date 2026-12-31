import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *
for name,cur in (('r20',0),('r20',1)):
  for st in (2,13):
    sc=Scene(name,cur); m=sc.m; r=sc.rec(st); print(name,cur,st,'record %x'%r,['%x'%m.u(r+4*i) for i in range(12)])
    q=Script(); q.seed(1,0); q.img('lit0',points=PT); q.A(0); sc.lit(q,'lit0',st); q.run(0); q.D(r,48); q.D(sc.pool,0x200000); O,t,rc=go(q,sc.regs,'end'); a=struct.unpack('>12I',O[0]); print('   after',['%x'%x for x in a]); M=np.frombuffer(O[1],'>u4'); x=m.u(r+8); n=0
    print('   at the start',['%08x'%v for v in M[(x-sc.pool)//4:][:8]],'at the end',['%08x'%v for v in M[(a[2]-sc.pool)//4-6:][:12]])
