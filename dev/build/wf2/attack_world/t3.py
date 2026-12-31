"""recordings: per list of step 8: which registers change between the draws of the plain caster program, what program lengths/slots are loaded in the WHOLE picture"""
import sys,collections; from fr import *
for name in sys.argv[1:]:
    F=Fr(name); s=best(F); G={}; slot=0; mx=0; starts=collections.Counter(); loads=collections.Counter(); ends=collections.Counter(); att=collections.Counter(); st8=collections.Counter(); seen={}; ch=collections.Counter(); nd=0
    prog={}; 
    for st,a,me,V,d in steps(F,s):
        if isinstance(me,str): continue
        ni=me>>16; m=me&0xffff
        if m==0x1e9c:
            loads[V[0]]+=1; slot=4*V[0]
            if len(V)>1: starts[V[1]]+=1; G[0x1ea0]=V[1]
            continue
        if m==0x1ea0: starts[V[0]]+=1
        if 0xb80<=m<0xc00: slot+=len(V); mx=max(mx,slot//4); continue
        for i,v in enumerate(V):
            r=m if ni else m+4*i
            if st==8:
                if r not in (0x1efc,) and not 0x1f00<=r<0x2000-16: 
                    if G.get(r)!=v: ch[r]+=1
            G[r]=v
    print(name,'program loads at slot',dict(loads),'starts',dict(starts),'highest slot written',mx)
    print('  registers that change inside step 8:',' '.join('%x:%d'%x for x in sorted(ch.items())))
