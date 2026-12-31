import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from cnt import *
import cnt
for rec,js in (('frame2','../sim/stat.json'),('frame3','../sim/stat3.json')):
    m,L,eye=table(rec,js); S=[d for d in L if d.step==15 and d.k=='SKIN']; cnt.SGN=-1; A=collections.Counter()
    for d in S:
        loc=not d.G[0x1680]>>31 or not d.G[0x16b8]>>31 or not d.G[0x181c]>>31 and d.G[0x1820]==0x10; I=sm.indices(d); t=int(fifo(I)); z=keep(d); k=int(fifo(z[0][z[1]].reshape(-1))) if z and z[1].any() else 0
        A['local' if loc else 'main',]+=1; A['T local' if loc else 'T main']+=t; A['keep local' if loc else 'keep main']+=k
        if loc: print('  local',d.no,'tri',len(I)//3,'T',t,'keep',k,'data',z is not None, 'vis',d.t['visible'],'raster',d.t['raster'],'cull',hex(d.G.get(0x183c,0)))
    print(rec,dict(A))
