import sys,collections; from fr import *
for name in ('frame2','frame3'):
    F=Fr(name); s=best(F); c=collections.Counter(); inv=collections.Counter(); prev=None; dep=collections.Counter(); w=collections.Counter()
    for st,a,me,V,d in steps(F,s):
        if me=='CALL': dep[(st,d)]+=1; continue
        if isinstance(me,str): continue
        m=me&0xffff
        for i,v in enumerate(V):
            r=m if me>>16 else m+4*i
            if r==0x1710: inv[st]+=1
            if r in (0x1738,0x173c,0x1454,0x1dac,0x1db0,0x1fc0,0x1e98,0x1e94,0x1ef8): w['%x=%x'%(r,v)]+=1
    print(name,'deepest call',max(d for (st,d),n in dep.items()),'1710 per step',dict(inv),'other registers',dict(w))
