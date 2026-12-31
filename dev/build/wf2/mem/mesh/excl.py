"""which pictures of the borders are also used by materials that must not take part? (memory copy 'fire')"""
import sys, os, struct, json; sys.argv=['x','fire']; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/mem']
import collections
from elem3 import *
G=json.load(open('@BO3@/build/wf2/mem/mesh/grids.json')); PT=0x14f2780
base,size,cnt=S.u32(PT+24*6),S.u32(PT+24*6+4),S.u32(PT+24*6+8); q=S.u32(PT+24*6+20); free=set()
while q and base<=q<base+size*cnt and q not in free: free.add(q); q=S.u32(q)
print('materials: %x size %x count %d free %d'%(base,size,cnt,len(free)))
def good(m):
    P=programs(m); im=[i for h,i in imgs(m) if h==0xa0ab1041]
    return bool(P) and all(p[1].startswith('effect_simple.hlsl#') for p in P) and all(p[2]&0x7ff in(0x165,0x125) and p[2]>>16&0x7ff==p[2]&0x7ff and p[2]&0x1800==0x800 and not p[3]&1 for p in P) and len(im)==1
B=collections.defaultdict(lambda:[0,0,collections.Counter()]); n=0; bad=0; ni=collections.Counter()
for i in range(cnt):
    m=base+size*i
    if m in free: continue
    n+=1
    try: L=imgs(m)
    except Exception as e: bad+=1; continue
    ni[len(L)]+=1; hit=[(h,im) for h,im in L if S.ok(im) and '%x'%S.u32(im+4) in G and S.u32(im+8)&0xff==0x29]
    if not hit: continue
    try: g=good(m)
    except Exception as e: g=False
    for h,im in hit:
        o='%x'%S.u32(im+4); e=B[o]
        if g and h==0xa0ab1041: e[0]+=1
        else:
            e[1]+=1
            try: e[2][('%x'%h,tuple(sorted({p[1][:28] for p in programs(m)}))[:2],tuple(sorted({'%x'%p[2] for p in programs(m)}))[:3])]+=1
            except Exception as x: e[2]['?']+=1
print(n,'materials, not readable',bad,'images per material',dict(ni.most_common(8))); print('pictures',len(B),'only good users',sum(1 for e in B.values() if not e[1]))
for o,e in sorted(B.items()):
    if e[1]: print(o,G[o][:3],G[o][3],'good',e[0],'other',e[1],e[2].most_common(3))
