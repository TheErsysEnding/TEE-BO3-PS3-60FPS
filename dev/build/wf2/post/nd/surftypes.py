"""types.py: names and kinds of the materials with our programs; surface types in the lists and the function that draws each type"""
from ndlib import *
import re
for sn in ('fire','r20'):
    S=Snap(sn); u=S.u32; P=Pools(S); fd,vp=view(u); T=u(vp+1904); name={x:S.cs(u(x),60) for x in P.items(7)}; own={x for x,n in name.items() if n.startswith('effect_simple.hlsl#')}
    ts={t:{(u(p+8) in own) for _,p in P.passes(t) if u(p+8)} for t in P.items(9)}; ours=[g for g in P.items(6) if True in ts.get(u(g+24),())]
    if sn=='fire': print('our materials by the beginning of the name',collections.Counter(S.cs(u(g),60).split('/')[0] for g in ours)); print('  technique sets',collections.Counter(re.sub(r'[0-9a-f]{6,}','#',S.cs(u(u(g+24)),60)) for g in ours).most_common(12))
    for i in range(24):
        C=collections.Counter()
        for j in range(u(T+48*i+4)):
            k=int.from_bytes(S.rd(u(T+48*i)+8*j,8),'big'); g=u(0x1975580+4*(k>>32&0xfff)); C[(k>>57 if 0 else k>>25&0x7f,k>>16&1,'OURS' if g in ours else S.cs(u(g),60).split('/')[0])]+=1
        if C: print(sn,'list',i,{'%x range %d %s'%k:n for k,n in sorted(C.items())})
