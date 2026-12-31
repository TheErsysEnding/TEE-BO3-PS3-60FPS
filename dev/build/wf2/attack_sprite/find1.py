import sys, struct; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
import numpy as np
D=open('@BO3@/build/patch/zm_all10.elf','rb').read()
W=np.frombuffer(D[:0xdb36cc//4*4],'>u4').astype(np.uint32)
# rldicl ra,rs,sh,mb: opcode 30, MD form: rs<<21|ra<<16|sh[1-5]<<11|mb[..]<<5|xo(0)<<2|sh0<<1|rc
def rldicl(sh,mb): return 30<<26|(sh&31)<<11|((mb&31)<<1|mb>>5)<<5|(sh>>5)<<1
from strref import own
for name,(sh,mb) in {'class (17..18)':(47,62)}.items():
    v=rldicl(sh,mb); m=(W&0xfc00fffe)==v
    L=[0x10000+4*i for i in np.flatnonzero(m)]
    print(name,'%08x'%v,len(L),' '.join('%x(%x)'%(a,own(a) or 0) for a in L))
