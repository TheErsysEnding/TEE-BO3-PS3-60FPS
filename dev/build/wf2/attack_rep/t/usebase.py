"""usebase.py : every load of 1987484 (address of the chip's memory) with what is done with the value (linear, 60 instructions)"""
import sys,struct,re; sys.path.insert(0,'@BO3@/src')
from xref import xref
from strref import own
L={}
import bisect
want=sorted({x for x,k,e in xref(0x1987484,4)}|{x for x,k,e in xref(0x1987488,4)})
rng=[(x-8,x+4*26) for x in want]
import io
f=open('@BO3@/build/dis12.txt',encoding='utf8',errors='replace'); i=0
T={}
for l in f:
    m=re.match(r'\s*([0-9a-f]+):\s*(.*)',l)
    if not m: continue
    a=int(m[1],16)
    if a>rng[-1][1]: break
    while i<len(rng) and a>=rng[i][1]+0x400: i+=1
    if any(b<=a<e for b,e in rng[max(0,i-3):i+6]): T[a]=re.sub(r'\s+',' ',m[2].strip())
for x in want:
    print('== %x in %x'%(x,own(x)))
    print('  '+' | '.join('%s'%T.get(a,'?') for a in range(x,x+4*22,4)))
