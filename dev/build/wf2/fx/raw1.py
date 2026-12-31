"""raw1.py: raw words of all instructions of the old and the new templates that read an interpolated input or a texture: every bit beside the known ones"""
import sys; sys.argv=['x']
from fxlib import *; import fxgen, fpdis
from simtool import N3,N2,N0
swp=lambda x:(x>>16)|((x&0xffff)<<16)
def dec(p):
    L=[]; o=0
    while o+16<=len(p):
        q=o//16; w=[swp(x) for x in struct.unpack_from('>4I',p,o)]; o+=16; op=w[0]>>24&63; n=3 if op in N3 else 2 if op in N2 else 0 if op in N0 else 1
        if any(v&3==2 for v in w[1:1+n]): o+=16
        L.append((q,w,op,n))
        if w[0]&1: break
    return L
T=templates(); bits=collections.defaultdict(collections.Counter)
for t in fxgen.ROLE:
    pr=T[t].prog if hasattr(T[t],'prog') else None
    if pr is None: print([x for x in dir(T[t]) if x[0]!='_']); break
    for which,p in (('old',pr),('new',fxgen.asm(fxgen.text(t))[0])):
        for q,w,op,n in dec(bytes(p)):
            ins=[j for j in range(n) if w[1+j]&3==1]
            if ins or op in (23,24): bits[which][('tex' if op in (23,24) else 'in',w[0]>>13&15,'src2 high %04x'%(w[3]>>19),'src1 high %x'%(w[2]>>28),'src0 high %x'%(w[1]>>30))]+=1
for k,v in bits.items():
    print(k)
    for a,b in sorted(v.items()): print('   ',a,b)
