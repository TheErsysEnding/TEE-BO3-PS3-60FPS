from dbg import *
import check as C
C.DEBUG=1
p,s,rom=setup('phys'); at=0x22000; hs=[int(x,16) for x in sys.argv[1].split(',')]; s.T=[t for t in s.T if t.head in hs]; res=[compile_trace(p,t,rom) for t in s.T]; W,head=link(p,res,at)
code={at+4*k:w for k,w in enumerate(W)}; back={a:pc for pc,a in head.items()}; p.isret = {p.base + 4 * k + 4: 1 for k, i in enumerate(p.I) if i.op in ('brsl', 'bisl')}
for r in res:
    b=r.b; print('--- %x frames escaped %s'%(r.head,b.escaped)); esc=set(); flags={}
    for q in range(8):
        T=C.Tab(); S=T.sym('in',1,0); M=C.Mem(S,rom,p); M.esc=esc; M.taint={}; M.oldflags=flags; exp,ne=C.original(p,T,M,b.pcs,b.endpc)
        print('round',q,'esc',esc,'new',ne,'same flags',M.flags==flags)
        if ne<=esc and M.flags==flags: break
        esc=esc|ne; flags=M.flags
    try: C.newside(p,T,M,code,r.addr,back,exp); print('ok')
    except C.Wrong as e: print(str(e)[:300])
    for x in sys.argv[2:]:
        x=int(x); print(x,str(T.k[x])[:1500])
    ev=exp[-1][3].ev; ns=[b.N[n] for n in b.order if b.N[n].k in('store','chan')]; print(len(ev),len(ns))
    print('checker',[(e[1][1] if e[1][0]==S else 'c' if e[0]=='c' else 'x') for e in ev]); print('ir     ',[(n.off if n.base==b.S else 'c' if n.k=='chan' else 'x') for n in ns])
    print('ir pcs',[('%x'%n.pc) for n in ns if n.k=='store'][:14])
