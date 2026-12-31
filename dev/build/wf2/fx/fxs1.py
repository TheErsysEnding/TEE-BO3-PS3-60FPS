"""fxs1.py snapshot: the buffers of the effect drawing (written by the job fx_draw) in a memory snapshot"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/fpload'); from snapmem import Snap; import struct, numpy as np
S=Snap(sys.argv[1] if len(sys.argv)>1 else 'fire'); print([(hex(a),hex(n)) for a,n,m,o in S.R])
u=S.u32; p=u(0x16f961c); print('fx system %x'%p, 'low', S.ok(0x16f961c))
sysb=0x1700000+0
for a in (0x16f961c,0x16f9618,0x16f9490): 
    if S.ok(a): print('%x: %x'%(a,u(a)))
print('system +2272.. ',[hex(u(p+k)) for k in (2272,2276,2280,2284,2288,2292,2296,2320,2324,2328,2332,2496,2500,2504,2508)])
