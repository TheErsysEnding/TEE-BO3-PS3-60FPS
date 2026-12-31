"""Which hashed names (dvars, script names) occur as 32 bit constants in the EBOOT code or data: dvarref.py name ..."""
import sys; sys.path.insert(0,'@BO3@/src')
from strref import *; from scrhash import h
C={}
for i,x in enumerate(e.W):
    if x>>26==15 and x>>16&31==0:
        r=x>>21&31; hi=(x&0xffff)<<16
        for j in range(i+1,min(i+14,len(e.W))):
            y=e.W[j]; op=y>>26
            if op==24 and y>>21&31==r: C.setdefault(hi|y&0xffff,[]).append(e.B+4*i); break
            if op in(12,13,14) and y>>16&31==r: d=y&0xffff; C.setdefault((hi+d-(0x10000 if d&0x8000 else 0))&0xffffffff,[]).append(e.B+4*i); break
            if op in(14,15) and y>>21&31==r: break
if __name__=='__main__':
    for n in sys.argv[1:]:
        v=h(n); print('%-32s %08x %s'%(n,v,[(hex(a),hex(own(a))) for a in C.get(v,[])][:5]))
