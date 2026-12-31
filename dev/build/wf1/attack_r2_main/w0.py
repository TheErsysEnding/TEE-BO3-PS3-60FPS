"""are the words that the new adder writes with 0 really unused: e464e0, queue+56, type+36? values in both snapshots; every place of the program with such a displacement in the queue code; watch in a main picture and a server frame"""
import sys,collections,struct,re; sys.argv=['x']; import x
for a in range(0x16d00,0x19600,4):
    l=x.line('o',a)
    if re.search(r'\b(36|60|104|56)\((r\d+)\)|,(36|60|104|108|56)$',l) and '(r1)' not in l and ',r1,' not in l: print('%x %s'%(a,l),end=' | ')
print()
from tst import *
Q=[0xe467d0,0xe46790,0xe46890,0xe46810,0xe46850,0xe46750]
for snap in ('fire','r20c'):
    m=mach(snap,'main',(),()); b=m.r32(0xded9f8); types=set()
    for lo,hi in ((0xdfe000,0xe00000),(0xe0b000,0xe0f000),(0xe12000,0xe15000)):
        for a in range(lo,hi,4):
            t=m.r32(a)
            if 0xdd0000<t<0x3000000 and m.mapped(t,40) and m.r32(a+4)<0x2000 and 0x10000<m.r32(t)<0xdd0000:
                s=m.read(m.r32(t),40).split(b'\0')[0]
                if len(s)>3 and all(32<c<127 for c in s): types.add(t)
    T=sorted(types); d=collections.Counter(q-p for p,q in zip(T,T[1:])); print(snap,'types',len(T),'%x..%x'%(T[0],T[-1]),'distances',d.most_common(4)); print('  type+36 not 0:',[('%x'%t,'%x'%m.r32(t+36)) for t in T if m.r32(t+36)][:9])
    print('  e464e0:',['%x'%m.r32(0xe464e0+4*i) for i in range(8)],' queue+56/+60:',[('%x'%q,'%x %x'%(m.r32(q+56),m.r32(q+60))) for q in Q]); n=m.r32(0xe46700)
    print('  records %x number %d'%(b,n),'record+104/108:',['%x %x'%(m.r32(b+160*i+104),m.r32(b+160*i+108)) for i in range(10)])
    # definitions with a type outside of the table
    W=[(0xe464e0,4)]+[(q+56,4) for q in Q]+[(t+36,4) for t in T]+[(b+160*i+104,4) for i in range(10)]; m.close()
