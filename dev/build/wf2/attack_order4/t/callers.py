"""callers.py addr...: every bl / b to an address in the main program"""
import sys,struct; import numpy as np; sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch']
from seg import off
f=np.memmap('@BO3@/build/patch/zm_t35s.elf','u1','r'); 
for a,b in ((0x10000,0xb7f000),(0xd00000,0xd66000)):
    try: w=np.frombuffer(f[off(f,a):off(f,a)+(b-a)//4*4].tobytes(),'>u4').astype(np.int64)
    except Exception as e: print('segment',hex(a),e); continue
    at=a+4*np.arange(len(w)); br=(w>>26)==18; d=(w&0x3fffffc); d=np.where(d&0x2000000,d-0x4000000,d); t=np.where(w&2,d,at+d)
    for x in sys.argv[1:]:
        x=int(x,16); print(hex(x),[(hex(at[i]),'bl' if w[i]&1 else 'b') for i in np.flatnonzero(br&(t==x))][:40])
