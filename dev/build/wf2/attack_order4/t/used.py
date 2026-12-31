import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name in ('r20','fire'):
    for cur in (0,1):
        sc=Scene(name,cur); print(name,cur,'fd %x pool %x pic %d used at start of the test %x, limit 36fb00; counters now'%(sc.fd,sc.pool,sc.pic,sc.used),[hex(sc.m.u(sc.fd+0xda260+4*i)) for i in range(4)],'surface bytes %x'%sc.m.u(sc.fd+0xca614), 'figures',len(sc.F),'surfaces',len(sc.E))
