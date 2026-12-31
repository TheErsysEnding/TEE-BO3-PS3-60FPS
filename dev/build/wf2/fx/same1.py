"""same1.py: which functions of the job fx_draw are the same as in r_shaderpatch (text output that is only used in front of a stop), and code that nobody calls or jumps to"""
import numpy as np, re, collections
A=np.fromfile('spj/shaderpatch.bin','>u4'); B=np.fromfile('spj/fx_draw.bin','>u4')
import struct
a=0x5900//4; pat=A[a:a+64]
def rel(x):                                                 # words that depend on the place are left out
    o=x>>23; return np.where((o>=0x40)&(o<0x100)&((o&3)==2)|((x>>25)==0x21)|((x>>23)==0x66)|((x>>23)==0x62)|((x>>23)==0x64),0,x)
ra,rb=rel(A),rel(B); best=[]
for i in range(len(B)-64): 
    n=(rb[i:i+64]==ra[a:a+64]).sum()
    if n>40: best.append((n,hex(4*i)))
print('text output of r_shaderpatch (5900) in fx_draw:',sorted(best)[::-1][:5])
# reachable code: from all branch targets
L={}
for l in open('spj/fx_draw.txt',encoding='latin1'):
    m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(\S+)\s*(.*)',l)
    if m: L[int(m[1],16)]=(m[3],m[4])
seen=set(); st=[0]
def tgt(x): m=re.search(r'0x([0-9a-f]+)',x); return int(m[1],16) if m else None
while st:
    p=st.pop()
    while p in L and p not in seen:
        seen.add(p); o,x=L[p]
        if o in ('brsl','brasl'): st.append(tgt(x))
        elif o in ('br','bra'): st.append(tgt(x)); break
        elif o in ('brz','brnz','brhz','brhnz'): st.append(tgt(x))
        elif o in ('bi','iret'): break
        elif o in ('stop','stopd'): pass
        p+=4
last=max(seen); un=[]; q=None
for p in sorted(L):
    if p>last: break
    if p not in seen:
        if q is None: q=p
    elif q is not None:
        if p-q>=32: un.append((q,p-q))
        q=None
print('reached',len(seen),'words up to %x'%last,'not reached (pointer calls?):',[('%x'%a,n) for a,n in un])
