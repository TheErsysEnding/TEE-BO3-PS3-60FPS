"""sorts.py: which surface lists can hold materials of our eight programs?  sort number (key bits) of all materials, by kind of program and by the list in which they were seen"""
from ndlib import *
for sn in ('fire','r20'):
    S=Snap(sn); u=S.u32; P=Pools(S); fd,vp=view(u); T=u(vp+1904); seen=collections.defaultdict(collections.Counter)
    print(sn,'fd %x view %x input %x (fd+%x) key[15] %08x key[14] %08x'%(fd,vp,u(vp+1908),u(vp+1908)-fd,u(u(vp+1908)+3960),u(u(vp+1908)+3952)),'lists',[u(T+48*i+4) for i in range(24)])
    name={x:S.cs(u(x),60) for x in P.items(7)}; own={x for x,n in name.items() if n.startswith('effect_simple.hlsl#')}; M=P.items(6); K=collections.defaultdict(collections.Counter); mk={}
    for g in M:
        k=int.from_bytes(S.rd(g+8,8),'big'); mk[g]=k
    for i in range(24):
        a=u(T+48*i)
        for j in range(u(T+48*i+4)):
            k=int.from_bytes(S.rd(a+8*j,8),'big'); g=u(0x1975580+4*(k>>32&0xfff)); seen[i][k>>44]+=1; assert mk[g]>>32&0xfff==k>>32&0xfff
    for i in seen: print('  list',i,{('%x'%a):n for a,n in sorted(seen[i].items())})
    tsown={}
    for ts in P.items(9): tsown[ts]={(u(p+8) in own) for _,p in P.passes(ts) if u(p+8)}
    for g in M:
        s=tsown.get(u(g+24),set()); K['ours' if s=={True} else 'mixed' if True in s else 'others'][mk[g]>>44]+=1
    for q in ('ours','mixed'): print('  materials',q,{('%x'%a):n for a,n in sorted(K[q].items())})
