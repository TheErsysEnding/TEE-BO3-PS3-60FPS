"""zrule.py: how many materials get the mark 'one picture' with other forms of the rule (flag 80 = flipbook on; proved with flip.py)"""
import sys; sn=sys.argv[1] if len(sys.argv)>1 else 'r20c'; sys.argv=['x']
from lib import *; from snapmem import Snap
S=Snap(sn); u=S.u32; P=lambda t:[int(v) for v in S.words(0x14f2780+24*t,6)]
def free(e):
    f=set(); q=e[5]
    while q: f.add(q); q=u(q)
    return f
R={'mine':lambda q:q[0xc8]>6 or bool(q[0xbc]&16 and (q[0xbe] or q[0xbc]&4) and (q[0xc0] or q[0xc1])),
   'with flag 80':lambda q:q[0xc8]>6 or bool(q[0xbc]&0x90==0x90 and (q[0xbe] or q[0xbc]&4) and (q[0xc0] or q[0xc1])),
   "fx's line 140":lambda q:q[0xc8]>6 or bool((q[0xc0] or q[0xc1]) and (q[0xbc]&32 or (q[0xbc]&16 and (q[0xbe] or q[0xbc]&4))))}
e=P(39); f=free(e); use=collections.defaultdict(list); F=collections.Counter()
for i in range(e[2]):
    a=e[0]+0x50*i
    if a in f: continue
    el=u(a+0x1c); n=sum(struct.unpack('>4H',S.rd(a+8,8)))
    for k in range(n if el else 0):
        q=S.rd(el+0x21c*k,0x21c); v,=struct.unpack_from('>I',q,0xe0)
        if q[0xc8]==13: M=[int(x) for x in S.words(v,4*q[0xc9])] if v else []
        else: M=[v] if q[0xc9]==1 else [u(v+64*j) for j in range(q[0xc9])] if v else []
        F[(q[0xbc]>>7&1,q[0xbc]>>4&1,q[0xbc]>>5&1)]+=1
        for m in M: use[m].append(q)
for t in (28,60,102,103):
    e=P(t); f=free(e)
    for i in range(e[2]):
        if e[0]+e[1]*i not in f:
            for v in S.words(e[0]+e[1]*i,e[1]//4): use[int(v)].append(None)
print('elements by (flag 80, 10, 20):',dict(F)); e=P(6); f=free(e); Z={k:set() for k in R}
for i in range(e[2]):
    a=e[0]+0x28*i
    if a in f: continue
    w=[int(v) for v in S.words(a,10)]; n=w[5]>>4&63
    if not w[8] or 0x5daffd11 not in [u(w[8]+32*k) for k in range(n)]: continue
    for k,r in R.items():
        if use.get(a) and all(q is not None and not r(q) for q in use[a]): Z[k].add(a)
for k in R: print('%-16s one picture: %d materials'%(k,len(Z[k])), 'more than mine: %d less: %d'%(len(Z[k]-Z['mine']),len(Z['mine']-Z[k])))
print('not used by any effect, film, tracer, laser, beam:',sum(1 for i in range(e[2]) if e[0]+0x28*i not in f and not use.get(e[0]+0x28*i) and u(e[0]+0x28*i+32) and 0x5daffd11 in [u(u(e[0]+0x28*i+32)+32*k) for k in range(u(e[0]+0x28*i+20)>>4&63)]))
