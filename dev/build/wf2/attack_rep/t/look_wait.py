import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t')
from t_scene import *
t=T('r20'); m=t.m; L=[]
def wait(q):
    R=q.regs.r; c={'r%d'%i:R[i]&0xffffffff for i in range(14,32)}; c.update({'sp+%d'%o:(R[1]&0xffffffff)+o for o in range(96,400,8)}); o=[]
    for k,p in c.items():
        if p&3==0 and 0x10000<p and q.mapped(p,48):
            j=struct.unpack('>12I',q.read(p,48))
            if 0x38000000<j[5]<0x39000000: o.append((k,'%x'%p,' '.join('%x'%x for x in j[:8])))
    L.append((q.regs.lr&0xffffffff,o)); return 0
m.hook(0x421594,py=wait); t.run(None)
for lr,o in L: print('%x'%lr,o)
