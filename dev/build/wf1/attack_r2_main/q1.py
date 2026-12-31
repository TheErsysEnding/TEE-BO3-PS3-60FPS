import sys,collections,struct; sys.argv=['x']; from tst import *
C=collections.Counter()
for snap in ('fire','r20c'):
    for who in ('main','server'):
        m=mach(snap,who,b'',())
        def h(m):
            g=m.regs.r; q,b,e=(g[i]&0xffffffff for i in (3,5,6)); lr=m.regs.lr&0xffffffff; f=lambda a: '%08x'%m.r32(a)
            C[(snap,who,'%x'%lr if lr!=0x59abfc else 'inner', 'begin %+d end %+d'%(b-q,e-q) if abs(b-q)<4096 else 'other', f(b+12) if lr!=0x59abfc else '', f(e+12) if lr!=0x59abfc else '', f(q+140) , f(q+156), 'answer %+d'%((g[7]&0xffffffff)-q) if abs((g[7]&0xffffffff)-q)<4096 else 'answer away')]+=1; return 'original'
        m.hook(0x59a8a8,py=h,log=False); r=go(m,who,snap); m.close()
for k,v in sorted(C.items()): print(v,k)
