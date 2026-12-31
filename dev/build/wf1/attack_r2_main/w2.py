import sys,struct; sys.argv=['x']; from tst import *
m=mach('fire','main',(),()); seen={}
for lo,hi in ((0xdfe000,0xe00000),(0xe0b000,0xe0f000),(0xe12000,0xe15000)):
    for a in range(lo,hi,4):
        t=m.r32(a)
        if 0xdd0000<t<0x3000000 and m.mapped(t,40) and m.r32(a+4)<0x2000 and 0x10000<m.r32(t)<0xdd0000:
            s=m.read(m.r32(t),40).split(b'\0')[0]
            if len(s)>3 and all(32<c<127 for c in s): seen.setdefault(t,(s.decode(),[]))[1].append(a)
for t in sorted(seen):
    print('%x %-28s %s | %s'%(t,seen[t][0],['%x'%a for a in seen[t][1]][:4],' '.join('%x'%m.r32(t+4*k) for k in range(10))))
m.close()
