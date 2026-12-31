import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t')
from tall_rep import *
t=X.T('r20'); m=t.m; t.latch=0; S0=nn(t.run(None)); print('words now %08x %08x'%(m.r32(0x3e57f0),m.r32(0x3ceb78)),'ON',sum(x==RS.ON for x in S0),'OFF',sum(x==RS.OFF for x in S0),'lists',sum(x[0]=='LIST' for x in S0))
f=lambda L:[tuple('%x'%y if isinstance(y,int) else y for y in z[:4]) for z in L]
for i,x in enumerate(S0):
    if x[0]==0x1a8: print(i,f(S0[max(0,i-3):i+4])); 
    if i>500: break
m.close()
