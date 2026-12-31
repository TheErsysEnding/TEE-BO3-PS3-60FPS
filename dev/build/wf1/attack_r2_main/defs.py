import sys; sys.path.insert(0,"@BO3@/src/ppc")
import ppcrun
m=ppcrun.Machine('@BO3@/build/patch/zm_t35s.elf',snap='@BO3@/logs/snap/fire'); b=m.r32(0xded9f8)
Q={0xe467d0:'PPE',0xe46790:'allfirst',0xe46890:'alllast',0xe46810:'SPE',0xe46850:'SPEfront',0xe46750:'main+SPE'}
# definitions: 48 bytes, +0 type (type+0 = name), +4 size, +8 counter, +20 queue
for lo,hi in ((0xdfe000,0xe00000),(0xe0b000,0xe0f000),(0xe12000,0xe15000)):
    a=lo
    while a<hi:
        t=m.r32(a)
        if 0xdd0000<t<0x3000000 and m.mapped(t,32) and m.r32(a+4)<0x2000:
            n=m.r32(t)
            if 0x10000<n<0xdd0000:
                s=m.read(n,40).split(b'\0')[0]
                q=m.r32(a+20)
                if len(s)>3 and all(32<c<127 for c in s) and (q==0 or q in Q or b<=q<b+1600 or q==0x212b6a0):
                    p,sp=m.r32(t+8),m.r32(t+12)
                    print('%x %-32s size %-4d count %-8d queue %-8s ppe %x spe %x  pending %x running %x'%(a,s.decode(),m.r32(a+4),m.r32(a+8),Q.get(q) or ('own%d'%((q-48-b)//160) if b<=q<b+1600 else '%x'%q),p,sp,m.r32(t+24),m.r32(t+28)))
        a+=4
