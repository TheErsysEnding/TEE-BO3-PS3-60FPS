"""fit5.py: block tests with fences: passes by units only, registers read per pass, measured cycles per block"""
import sys
from fit2 import *
BD=bench(); D,F=BD; o=dict(cyc2.DEF)
def H(p):
    """half registers read from the register file (by components)"""
    s=set()
    for i,u in zip(p.ins,p.at):
        for r,c in i.regs.items():
            c&=~WB.get(r,0) if 0 else c
            if c&15: s.add(2*r)
            if c>>4: s.add(2*r+1)
    return s
if __name__=='__main__':
    b=len(cyc2.pack(F[:-1],o)); n=0
    for s,k,m,L,raw in D:
        if s in ('n1','n2','textur') or k[0]=='#': continue
        f=len(F)-1; T=L[f:-1]; nf=sum(i.op=='fenct' for i in T)
        if k[0]=='~' or nf<4:
            if '-a' in sys.argv: P=cyc2.pack(L[:-1],o); print('chain %-86s %6.2f passes %3d cost %3d'%(k[:86],m,len(P)-b,cyc2.cyc(L[:-1],o)-cyc2.cyc(F[:-1],o)))
            continue
        one=[]; seen=0
        for i in T:
            if i.op=='fenct': seen+=1; continue
            if seen==1: one.append(i)
        P=cyc2.pack(one,o); c=sum(cyc2.price(p,o) for p in P); r=m/4; n+=1
        if abs(r-c)>.2 or '-b' in sys.argv: print('%-100s %5.2f passes %d cost %d  %s'%(k[:100],r,len(P),c,' / '.join('r%s w%s'%(sorted(p.names),sorted(p.wr)) for p in P)))
    print(n,'blocks')
