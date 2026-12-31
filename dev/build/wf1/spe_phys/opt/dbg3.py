from dbg import *
import check as C
p,s,rom=setup('phys'); at=0x22000; h=int(sys.argv[1],16); res=[compile_trace(p,t,rom) for t in s.T]; W,head=link(p,res,at)
code={at+4*k:w for k,w in enumerate(W)}; back={a:pc for pc,a in head.items()}
for r in res:
    if r.head==h:
        try: C.check(p,r.b.pcs,r.b.endpc,code,r.addr,back,rom)
        except C.Wrong as e: print(str(e)[:300])
        k=int(sys.argv[2]); e,so,q=r.stubs[k]; x=r.stubaddr[e]; print('exit',k,'to',q.to,q.dyn,'pc %x'%q.pc,'lvl',q.lvl,'pend',q.pend); N=r.b.N
        print('regs',{a:v for a,v in q.regs.items() if not(N[v].k=='in' and N[v].imm==a)})
        for o in so:
            print('   ','   |   '.join('%s d%s s%s %s [%s] %s'%(z[0].op,z[2],z[1],z[0].imm,z[0].node,N[z[0].node] if z[0].node is not None else '') for z in o if z))
        if len(sys.argv)>3:
            for c,(a,b) in enumerate(r.main):
                if a or b: print('%4d  %-60s %s'%(c,'%s %s <- %s %s [%s]'%(a[0].op,a[2],list(a[1]),a[0].imm if a[0].imm is not None else '',a[0].node) if a else '','%s %s <- %s %s [%s]'%(b[0].op,b[2],list(b[1]),b[0].imm if b[0].imm is not None else '',b[0].node) if b else ''))
