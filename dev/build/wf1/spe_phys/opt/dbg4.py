from dbg import *
import check as C
p,s,rom=setup(sys.argv[2] if len(sys.argv)>2 else 'phys'); at=0x22000; hs=[int(x,16) for x in sys.argv[1].split(',')]; s.T=[t for t in s.T if t.head in hs]; res=[compile_trace(p,t,rom) for t in s.T]; W,head=link(p,res,at)
code={at+4*k:w for k,w in enumerate(W)}; back={a:pc for pc,a in head.items()}
def k(T,x,d=3):
    if type(x) is int and 0<x<len(T.k) and d: return '('+' '.join(k(T,y,d-1) if n else str(y) for n,y in enumerate(T.k[x]))+')'
    return str(x)[:80]
p.isret = {p.base + 4 * k + 4: 1 for k, i in enumerate(p.I) if i.op in ('brsl', 'bisl')}
for r in res:
    b=r.b; print('--- %x frames escaped %s'%(r.head,b.escaped))
    esc=set(); flags={}
    for q in range(8):
        T=C.Tab(); S=T.sym('in',1,0); M=C.Mem(S,rom,p); M.esc=esc; M.taint={}; M.oldflags=flags; exp,ne=C.original(p,T,M,b.pcs,b.endpc)
        if ne<=esc and M.flags==flags: break
        esc=esc|ne; flags=M.flags
    print('checker escaped',esc)
    ev=exp[-1][3].ev
    try: C.newside(p,T,M,code,r.addr,back,exp); print('ok')
    except C.Wrong as e:
        print(str(e)[:1500])
    print([(e[0],len(e[3].ev),'%x'%e[2] if type(e[2]) is int else e[2]) for e in exp])
    print([(b.N[x].op,sum(1 for y in b.order if y<x and b.N[y].k in('store','chan')),'%x'%b.N[x].pc) for x in b.exits])
