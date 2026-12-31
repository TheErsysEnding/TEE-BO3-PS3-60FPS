"""desat.py: who uses the material constant 5daffd11 (desaturation)?  all techniques of all materials of the snapshot, pixel and vertex arguments"""
from fxlib import *
S=snap(); u=S.u32; PO={x['pool']:x for x in assets(S)}; C=collections.Counter(); W=collections.Counter(); H='5daffd11'; TC={}; has=collections.Counter(); val=collections.Counter()
def tech(t):
    if t not in TC:
        w=[int(x) for x in S.words(t,12)]; b=S.rd(t+20,8); L=[]
        for k in range(sum(b[:4])): a=S.rd(w[11]+8*k,8); L.append((a[0],a[1],a[2]<<8|a[3],a[4:]))
        TC[t]=(w[4],w[3],L)
    return TC[t]
nm=0; other=collections.Counter()
for m in range(0x137da40,0x137da40+0x28*5120,0x28):
    w=[int(x) for x in S.words(m,10)]
    if not (0x30000000<=w[0]<0x3a000000 and 0x13bc0a0<=w[6]<0x13d1860): continue
    nm+=1; nc=w[5]>>4&63 if w[8] else 0; con={S.rd(w[8]+32*k,4).hex():struct.unpack('>4f',S.rd(w[8]+32*k+16,16)) for k in range(nc)}; ent=S.rd(w[4],40); fx=0; use=0
    for ty in range(37):
        t=u(w[6]+12+4*ty)
        if not t or ent[ty]==255: continue
        ps,vs,L=tech(t); n=PO[ps]['name'].split('#')[0] if ps in PO else '?'
        if n.startswith('effect_simple'): fx=1
        for tp,st,dest,x in L:
            if tp==1 and x.hex()==H: C['pixel' if st==1 else 'vertex',n,dest]+=1; use=1
    has['has constant' if H in con else 'no constant','effect_simple' if fx else 'other','used' if use else 'not used']+=1
    if H in con: val[con[H]]+=1
print(nm,'materials',dict(has)); print(C.most_common(20)); print(val.most_common(12))
