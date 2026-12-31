"""code that nobody can reach (from the start of the program, by calls, by addresses in data)"""
from prog import *; sys.path.insert(0,'..'); from lst import image
for k,te in (('phys',0x15940),('coll',0x12b30)):
    p=Prog(image(k),text_end=te); seen=set(); st=[0x4000,0x4010,0x4080]; 
    for j,i in enumerate(p.I):
        if i.op=='ila' and p.base<=i.imm<te and not i.imm&3 and p.base+4*j<te: st.append(i.imm)
    for w in p.W[(te-p.base)>>2:]:
        if p.base<=w<te and not w&3: st.append(w)
    while st:
        a=st.pop()
        while p.base<=a<te and a not in seen:
            seen.add(a); i=p.ins(a); o=i.op; t=target(i,a) if o in BR else None
            if t is not None: st.append(t)
            if o in('br','bra','bi','iret','stop'): break
            a+=4
    prof=set(int(l.split()[0],16) for l in open('../prof_%s.txt'%k)); print(k,'executed but not reached',len(prof-seen))
    L=[]; a=p.base
    while a<te:
        if a in seen: a+=4; continue
        b=a
        while b<te and b not in seen: b+=4
        if b-a>=64: L.append((b-a,a))
        a=b
    print(k,'reachable',4*len(seen),'of',te-p.base,'dead pieces >= 64 bytes:',sum(x[0] for x in L),' '.join('%x+%x'%(a,n) for n,a in sorted(L,reverse=True)[:30]))
    hot=4*len(prof); print('  executed in the capture',hot)
