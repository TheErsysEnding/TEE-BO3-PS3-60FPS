"""every job that one picture (main) or one server frame adds: queue, type flags (PPE function, SPE program)"""
import sys, collections; sys.stdout.reconfigure(encoding='utf8', errors='replace'); from base import *
Q={0xe467d0:'PPE',0xe46790:'allfirst',0xe46890:'alllast',0xe46810:'SPE',0xe46850:'SPEfront',0xe46750:'main+SPE'}
for snap in ('r20c','fire'):
    for who in ('main','server'):
        m = mk(snap, who); C = collections.Counter(); order=[]; b=m.r32(0xded9f8)
        def f(kind):
            def g(m):
                r=m.regs.r; d=r[3]&0xffffffff; ty=m.r32(d); a5=r[5]&0xffffffff; a6=r[6]&0xffffffff
                q=a6 or m.r32(d+20)
                ppe,spe=m.r32(ty+8),m.r32(ty+12)
                if not q: q=0xe467d0 if not spe else (0xe46750 if ppe else 0xe46810)
                qn=Q.get(q) or ('own%d'%((q-48-b)//160) if b<=q<b+1600 else '%x'%q)
                C[(qn,ty,d,m.regs.lr&0xffffffff,bool(ppe),bool(spe))]+=1; order.append((qn,ty)); return 'original'
            return g
        m.hook(0xd20128, py=f('ja'), args=0, log=False)
        r=go(m, who, snap); print('==',snap,who,r.n,m.where(r)[:60],'jobs',sum(C.values()))
        by=collections.Counter()
        for (qn,ty,d,lr,p,s),n in C.items(): by[(qn,'ppe' if p else '','spe' if s else '')]+=n
        print('  by queue',dict(by))
        for (qn,ty,d,lr,p,s),n in sorted(C.items(),key=lambda x:(x[0][0],-x[1])):
            nm=m.read(m.r32(ty),40).split(b'\0')[0].decode('latin1') if ty and m.mapped(m.r32(ty),40) else '?'
            print('%4d %-9s type %x def %x from %x in %s ppe %x spe %x %s'%(n,qn,ty,d,lr,m.name(lr),m.r32(ty+8),m.r32(ty+12),nm))
        m.close()
