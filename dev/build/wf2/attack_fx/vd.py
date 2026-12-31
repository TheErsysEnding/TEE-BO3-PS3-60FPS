"""vd.py: vertex declarations of the passes that use the eight templates, all snapshots; every technique type"""
from lib import *; import snapmem
def cs(S,a):
    try: return S.cs(a,60)
    except Exception: return '?'
for sn in ('r20c','fire','r20'):
    S=snapmem.Snap(sn); C=collections.Counter(); PO=S.u32(0x14f2780+24*7); TS=S.u32(0x14f2780+24*9); n=S.u32(0x14f2780+24*9+8); sz=S.u32(0x14f2780+24*9+4); fr=set(); q=S.u32(0x14f2780+24*9+20)
    while q>=TS and q<TS+n*sz and q not in fr: fr.add(q); q=S.u32(q)
    seen=0; nm={}
    for i in range(n):
        t=TS+sz*i
        if t in fr: continue
        for ty in range(37):
            te=S.u32(t+12+4*ty)
            if not (0x10000<=te<0x40000000): continue
            ps=S.u32(te+8+8); vd=S.u32(te+8); vp=S.u32(te+8+4)
            if not (0x10000<=ps<0x40000000): continue
            nam=cs(S,S.u32(ps))
            if nam.startswith('effect_simple.hlsl#'):
                C[(nam[19:27],hex(vd),hex(vp),ty)]+=1; nm.setdefault((nam[19:27]),set()).add(cs(S,S.u32(t)))
    print(sn,'technique set size',sz)
    for k,v in sorted(C.items()): print('  ',k,v)
    for k,v in sorted(nm.items()): print('  ',k,sorted(v))
    vds=sorted(set(k[1] for k in C))
    for v in vds:
        a=int(v,16); print('  decl',v,S.rd(a,64).hex(' ',4))
