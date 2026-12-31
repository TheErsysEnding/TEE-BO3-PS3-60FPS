from dbg import *
p,s,rom=setup('phys'); h=[int(x,16) for x in sys.argv[1:]]; res=[compile_trace(p,t,rom) for t in s.T]; W,head=link(p,res,0x22000)
checkall(p,res,W,head,0x22000,rom,30)
for r in res:
    if r.head in h:
        for k in range(r.nwords): print('%x %s'%(r.addr+4*k,text(dec(W[(r.addr-0x22000)//4+k]),r.addr+4*k)),end=('\n' if k&1 else '    |    '))
        print()
        for e,so,q in r.stubs[:4]:
            x=r.stubaddr[e]; print('stub',x and hex(x[0]),'to',q.to and hex(q.to),q.dyn)
            if x:
                for k in range(x[3]): print('   %x %s'%(x[0]+4*k,text(dec(W[x[1]+k]),x[0]+4*k)),end='\n' if k&1 else '    |    ')
                print()
