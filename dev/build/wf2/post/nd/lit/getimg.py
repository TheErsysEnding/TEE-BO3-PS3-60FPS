import sys; sys.path[:0]=['@BO3@/src']; from elfppc import Elf
E=Elf('@BO3@/build/bo3zmt35s.elf'); r=E.u(0x1cc57fc) if False else None
import struct
for a in (0xe0cd60,): print(hex(a),['%x'%E.u(a+4*i) for i in range(8)])
d=b''.join(struct.pack('>I',E.u(0xb81e80+4*i)) for i in range(132704//4)); open('@BO3@/build/wf2/post/nd/lit/lit35.bin','wb').write(d); o=open('@BO3@/build/spe/r_draw_lit.bin','rb').read()
D=[i for i in range(0,len(d),4) if d[i:i+4]!=o[i:i+4]]; P=[]
for i in D:
    if P and i-P[-1][1]<=16: P[-1][1]=i
    else: P.append([i,i])
print(len(D),'words different from the original:',[('%x'%(a+0x4000),'%x'%(b+0x4004)) for a,b in P])
