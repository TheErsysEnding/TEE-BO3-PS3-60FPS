"""who asks for the seconds in one picture (main) / one server frame: chain of callers, entry"""
import sys, collections; from base import *
for snap in ('r20c','fire'):
    for who in ('main','server'):
        m=mk(snap,who); C=collections.Counter(); D=collections.Counter()
        def f(m):
            r1=m.regs.r[1]&0xffffffff; q=[]; a=r1
            for i in range(7):
                a=m.r32(a+4)
                if not a: break
                q.append('%x'%m.fn(m.r32(a+20)-4))
            C[('%x'%(m.regs.lr&0xffffffff),' < '.join(q))]+=1; return 'original'
        m.hook(0x953208,py=f,args=0,log=False)
        E=collections.Counter()
        def g(m): E[(m.regs.r[3]&0xffffffff)]+=1; return 'original'
        m.hook(0x4c9f3c,py=g,args=0,log=False)
        r=go(m,who,snap); print('==',snap,who,sum(C.values()))
        for (l,q),n in C.most_common(20): print('%4d %s %s'%(n,l,q))
        for a,n in list(E.items())[:12]: print('   4c9f3c entry %x x%d'%(a,n),['%08x'%x for x in m.r32(a,8)] if m.mapped(a,32) else '')
        m.close()
