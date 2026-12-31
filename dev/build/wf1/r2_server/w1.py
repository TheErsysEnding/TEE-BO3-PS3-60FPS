import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, cmpsv, mk
X,S=cmpsv.extra(['link']); AD=0x1103ed0
for k,x in (('old',()),('new',X)):
    m=sv.mk('fire',clean=1,extra=x); print(k,'before',m.read(AD,16).hex()); g=cmpsv.steps(m,'fire'); m.watch(0x1103ed4,4) if hasattr(m,'watch') else None
    n,r=next(g); print(n,m.read(AD,16).hex()); W=getattr(m,'watched',None); 
    if W: print([x for x in (W() if callable(W) else W)][:20])
    m.close()
