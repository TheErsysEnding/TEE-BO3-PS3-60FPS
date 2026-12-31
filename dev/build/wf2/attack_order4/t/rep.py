import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name in ('r20','fire'):
    for cur in (0,1):
        sc=Scene(name,cur); m=sc.m; R=m.u(0x20d4074); b=(sc.fd&128)*384*4; a=R+0x40000+b; print(name,cur,'fd %x counter %d report memory %x first own report %x'%(sc.fd,m.u(sc.fd+0xdac7c),R,a),[any(r[1]<=a<r[1]+r[2] for r in sc.regs)])
        try: print(['%08x'%m.u(a+4*i) for i in range(8)])
        except Exception as e: print('not recorded',e)
