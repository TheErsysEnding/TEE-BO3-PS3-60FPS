"""materials that still need the copy after the exchange, that are not postfx: sort, key, state bits"""
import sys, io, contextlib
b=io.StringIO()
with contextlib.redirect_stdout(b): import mats
S=mats.S; u=S.u32; name=mats.name
EIGHT='84eaf22a f8527630 df736c10 ee56714d 4ca6cd11 bbc1ecdb b40d2c2a ba2b94b3'.split()
def left(ts):
    r=set()
    for i,k,l,st in mats.use.get(ts,()):
        t=u(ts+12+4*i); p=t+8+40*k; n=name(u(u(p+8)))
        if not (n.startswith('effect_simple.hlsl#') and n[19:27] in EIGHT): r.add((n,i))
    return r
F=[g for g in mats.MT if left(u(g+24))]
print(mats.sn,'foreign after the exchange',len(F))
PL={u(0x1975580+4*i):i for i in range(4096) if u(0x1975580+4*i)}
for g in F:
    n=name(u(g)); k=int.from_bytes(S.rd(g+8,8),'big')
    if not n.startswith(('postfx','cg_','generic')):
        st=[(int(a),int(b_)) for a,b_ in S.words(u(g+36),2*(u(g+20)>>10&15)).reshape(-1,2)] if u(g+36) else []
        print('%x %-60s sort %d place %d key %016x set %s'%(g,n,k>>58,PL.get(g,-1),k,name(u(u(g+24)))[:50]),sorted({x for x,_ in left(u(g+24))}),['%x %x'%s for s in st][:4])
import collections
C=collections.Counter(); 
for g in mats.MT:
    if u(g+24) in mats.use: C[(int(S.rd(g+8,1)[0])>>2, bool(left(u(g+24))))]+=1
print('sorts of all materials with 14 (sort, foreign): count',sorted(C.items()))
C=collections.Counter(int(S.rd(g+8,1)[0])>>2 for g in mats.MT); print('sorts of all materials',sorted(C.items()))
