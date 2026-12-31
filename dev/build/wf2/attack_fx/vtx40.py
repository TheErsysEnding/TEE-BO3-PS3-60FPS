"""vtx40.py: places of the program that calculate n * 40 = (n << 5) + (n << 3); short functions first"""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from strref import *
import bisect
O={}; W=e.W
def sl(w):
    if w>>26==21 and (w>>6&31)==0 and w>>11&31 in(3,5) and (w>>1&31)==31-(w>>11&31): return w>>21&31,w>>16&31,w>>11&31
    if w>>26==30 and (w>>2&7)==1:                       # rldicr rA,rS,n,63-n
        n=(w>>11&31)|((w>>1&1)<<5); 
        if n in(3,5): return w>>21&31,w>>16&31,n
for i,w in enumerate(W):
    s=sl(w)
    if not s: continue
    for j in range(i+1,min(i+7,len(W))):
        t=sl(W[j])
        if t and t[0]==s[0] and t[2]!=s[2]:
            for k in range(j+1,min(j+7,len(W))):
                x=W[k]
                if x>>26==31 and (x>>1&0x1ff)==266 and {x>>16&31,x>>11&31}=={s[1],t[1]}: O.setdefault(own(e.B+4*i),[]).append(e.B+4*i); break
            break
R=[]
for f,A in O.items():
    j=bisect.bisect_right(e.starts,f); n=(e.starts[j]-f)//4 if j<len(e.starts) else 0; R.append((n,f,A))
R.sort(); print(len(R),'functions')
for n,f,A in R:
    if 0x10000<=f<0xb80000: print(hex(f),'len',n,[hex(a) for a in A][:4],'called',len(e.calls.get(f,[])),[hex(own(c)) for c in e.calls.get(f,[])][:8])
