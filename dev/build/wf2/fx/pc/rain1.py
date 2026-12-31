"""rain1.py: the rain draws (vertex program with c[388] as size, 2048 triangles) of a recorded picture: format, addresses, constants, how many quads are inside of the view"""
import sys; sys.path[:0]=['@BO3@/build/wf2/vp']
from vplib import *; import numpy as np
f32=lambda v: struct.unpack('>f',struct.pack('>I',v))[0]
for name in sys.argv[1:]:
    m=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%name)
    import cmdscan
    k=0
    for d in frame(m,consts=True,allstate=True):
        if d.n not in (6144,): continue
        k+=1; print(name,'step',d.step,'vp %x fp %x prim %d kind %s n %d batches %d idx %x fmt %x base %x baseidx %s'%(d.vp or 0,d.fp,d.prim,d.kind,d.n,len(d.batches),d.idxaddr,d.idxfmt,d.base or 0,d.baseidx),'attr',[(j,'%x'%d.fmt[j],'%x'%d.off[j]) for j in range(16) if d.fmt[j]>>4&15],'inmask %x'%(d.inmask or 0))
        if k<2: print('   blend %x %x %x depthfunc %x mask %x'%tuple(d.G.get(x,0) for x in (0x310,0x314,0x318,0xa6c,0xa70)), {hex(x):hex(v) for x,v in d.G.items() if x in (0x1d8c,0x1fd8,0x183c,0x1ee8,0x1ee0)})
        for q in (372,373,374,375,376,377,378,379,388,396,397,398,399,400,401,402):
            print('   c[%d]'%q,['%.4g'%f32(d.const.get(4*q+j,0)) for j in range(4)])
