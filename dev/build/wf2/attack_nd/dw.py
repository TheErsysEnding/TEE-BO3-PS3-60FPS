"""dw.py: materials that write depth, by sort; the lists they go to are drawn behind step 23 when sort < 4 or 9.. (14,15,16,19,20)"""
import sys, io, contextlib, collections
b=io.StringIO()
with contextlib.redirect_stdout(b): import mats
S=mats.S; u=S.u32; name=mats.name
C=collections.Counter(); ex=collections.defaultdict(list)
for g in mats.MT:
    n=u(g+20)>>10&15; p=u(g+36); so=int(S.rd(g+8,1)[0])>>2
    if not p: C[so,'no state']+=1; continue
    W=S.words(p,2*n).reshape(-1,2)
    dw=any(int(b_)&1 for a,b_ in W); C[so,'depth write' if dw else 'none']+=1
    ex[so,dw].append(name(u(g)))
print(sorted(C.items(),key=str))
for k in sorted(ex,key=str):
    if k[0] in (0,9,16,60): print(k,len(ex[k]),ex[k][:14])
