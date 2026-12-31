import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t')
from tall_rep import *
t=X.T('r20'); m=t.m; t.latch=0; a=int(J['rep_rep']['at'],16); n=0
m.hook(a,trace=True,args=4,name='rep_list'); m.hook(0x3e57f0,trace=True,args=4,name='3e57f0'); S0=nn(t.run(None)); L=t.r.ext; print(len(L),[(hex(x[0]),['%x'%y for y in x[1]][:4]) for x in L if x[0] in (a,0x3e57f0)][:8]); print('word %08x %08x %08x'%(m.r32(0x3e57f0),m.r32(0x3e57f4),m.r32(0x3e57f8)))
m.close()
