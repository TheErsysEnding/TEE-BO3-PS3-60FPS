"""shc.py rec: constants and state of the figure draws in the shadow steps"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); last=None
F=lambda v: np.frombuffer(np.asarray(v).astype('>u4').tobytes(),'>f4').astype(float)
for d in L:
    if d.step not in (8,9) or d.k!='SKIN': continue
    C=F(d.C).reshape(512,4); k=(d.C[370:380].tobytes(),)
    if k!=last:
        print('step',d.step,'draw',d.no,'eye',eye if eye is None else [round(float(x),2) for x in np.asarray(eye).reshape(-1)[:4]])
        for i in range(368,381): print('   c%d'%i,[round(float(x),6) for x in C[i]])
        print('   state',{hex(r):hex(v) for r,v in sorted(d.G.items()) if r in (0x2c0,0x2c4,0xa00,0xa04,0xa20,0xa24,0xa28,0xa2c,0xa30,0xa34,0xa38,0xa3c,0x8c0,0x8c4,0x200,0x204,0x394,0x398,0x1830,0x183c,0x1834,0xa6c,0xa70,0xa74,0xa60,0xa64,0xa68,0xa78,0xa7c,0x1d78,0x1d7c)}); last=k
print({hex(r) for d in L if d.step==8 for r in d.G})
