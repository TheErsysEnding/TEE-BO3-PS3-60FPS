"""functions with the same code (branches inside relative, calls by their target)"""
from prog import *; sys.path.insert(0,'..'); from lst import image; import collections
for k,te in (('phys',0x15940),('coll',0x12b30)):
    p=Prog(image(k),text_end=te); F=set([0x4010])
    for j,i in enumerate(p.I):
        a=p.base+4*j
        if i.op in('brsl','brasl'): F.add(target(i,a))
        if i.op=='ila' and p.base<=i.imm<te and not i.imm&15: F.add(i.imm)
    for w in p.W[(te-p.base)>>2:]:
        if p.base<=w<te and not w&3: F.add(w)
    F=sorted(f for f in F if f is not None and p.base<=f<te); D=collections.defaultdict(list)
    for f,g in zip(F,F[1:]+[te]):
        key=[]
        for a in range(f,g,4):
            i=p.ins(a); t=target(i,a) if i.op in BR else None
            key.append((i.op,t if t is not None and not f<=t<g else (t-f if t is not None else None),i.rt,i.ra,i.rb,i.rc,i.imm if t is None else 0))
        while key and key[-1][0] in('nop','lnop'): key.pop()
        D[tuple(key)].append((f,g-f))
    print(k,len(F),'functions; same:'); s=0
    for q,L in D.items():
        if len(L)>1: s+=(len(L)-1)*4*len(q); print('  %d bytes: %s'%(4*len(q),' '.join('%x'%f for f,_ in L)))
    print('  sum',s)
    if k=='phys': print(' '.join('%x+%x'%(f,g-f) for f,g in zip(F,F[1:]+[te])))
