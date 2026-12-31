"""lis1.py: main processor code that builds the head of a record 0xca of the job r_shaderpatch"""
import numpy as np
E=np.memmap('@BO3@/input/EBOOT.elf',np.uint8,'r'); w=np.frombuffer(E[:0xc00000-0x10000].tobytes(),'>u4')
for a in np.nonzero(((w>>26)==15)&((w&0xffff)==0xca00))[0]: print('lis  %x  r%d r%d'%(0x10000+4*a,w[a]>>21&31,w[a]>>16&31))
for a in np.nonzero((((w>>26)==14)&((w&0xffff)==0xffca)))[0][:60]: print('li ca %x r%d r%d'%(0x10000+4*a,w[a]>>21&31,w[a]>>16&31))
for a in np.nonzero(((w>>26)==25)&((w&0xffff)==0xca00))[0]: print('oris %x'%(0x10000+4*a))
