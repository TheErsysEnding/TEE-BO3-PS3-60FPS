from dbg import *
p,s,rom=setup('phys'); h=int(sys.argv[1],16); s.T=[t for t in s.T if t.head==h]; r=compile_trace(p,s.T[0],rom); b=r.b; N=b.N
for n in b.order:
    q=N[n]
    if q.k in('exit','store','chan','halt','end'): 
        c=[ (t,k) for t,cc in enumerate(r.main) for k,o in enumerate(cc) if o and o[0].node==n and o[0].d is None]
        print(n,q.k,q.op,'pc %x'%q.pc,'off',q.off,'cycle',c, 'dep on exit', [x for x in q.dep if N[x].k=='exit'])
