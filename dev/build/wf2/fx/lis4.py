"""lis4.py: main program: 'lis r,4' (0x40000) near a shift by 4 (index * 16) in the drawing code 3d0000..460000: readers of the surface list"""
import numpy as np
E=np.memmap('@BO3@/input/EBOOT.elf',np.uint8,'r'); w=np.frombuffer(E[:0xa00000-0x10000].tobytes(),'>u4').astype(np.int64)
op=w>>26
for i in np.nonzero((op==15)&((w&0xffff)==4))[0]:
    a=0x10000+4*int(i)
    if not (0x3c0000<=a<0x470000 or 0x270000<=a<0x2a0000): continue
    near=w[max(0,i-12):i+14]; sh=[x for x in near if (x>>26)==21 and (x>>11&31)==4 and (x>>6&31)==0]
    print('%x'%a,'lis r%d,r%d,4'%(w[i]>>21&31,w[i]>>16&31),'shift 4 near' if sh else '')
