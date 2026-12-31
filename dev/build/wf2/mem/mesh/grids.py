"""grids.py: which grids of frames do the effects of the map use for a picture? (from the memory copy 'fire'); writes grids.json: chip offset -> [w, h, format, [[cols, rows], ..]]"""
import sys, os, struct, json; sys.argv=['x','fire']; os.environ.setdefault('BUILD','bo3zm19s'); sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/mem']
import collections
from elem3 import *
MS={}; PG=collections.defaultdict(set)
for x,k,e,ty,ms in el:
    q=bytes(S.rd(e+0xc0,8)); lc,lr=q[0],q[1]
    if lc+lr>6 or len(ms)>32: continue
    for m in ms:
        if m not in MS:
            P=programs(m); im=[i for h,i in imgs(m) if h==0xa0ab1041]; g=bool(P) and all(p[1].startswith('effect_simple.hlsl#') for p in P) and all(p[2]&0x7ff in(0x165,0x125) and p[2]>>16&0x7ff==p[2]&0x7ff and p[2]&0x1800==0x800 and not p[3]&1 for p in P) and len(im)==1
            if g: w8,wh=S.u32(im[0]+8),S.u32(im[0]+16); w,h=wh>>16,wh&0xffff; g=w8&0xff==0x29 and w8>>8&0xff in(0x86,0x88) and all(v&v-1==0 and 8<=v<=2048 for v in(w,h))
            MS[m]=(im[0],w,h,w8>>8&0xff,S.u32(im[0]+4)) if g else None
        z=MS[m]
        if z is None or z[1]>>lc<8 or z[2]>>lr<8: continue
        PG[z[4],z[1],z[2],z[3]].add((1<<lc,1<<lr))
json.dump({'%x'%k[0]:[k[1],k[2],k[3],sorted(v)] for k,v in PG.items()},open('@BO3@/build/wf2/mem/mesh/grids.json','w')); print(len(PG),'pictures', sum(len(v) for v in PG.values()),'grids'); print([(hex(k[0]),sorted(v)) for k,v in PG.items() if len(v)>1])
