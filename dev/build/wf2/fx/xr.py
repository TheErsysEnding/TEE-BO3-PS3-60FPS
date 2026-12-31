"""xr.py addr...: places in the main program that build an address (lis + addi/ori/load) within 40 instructions of the lis (hex addresses)"""
import sys, numpy as np
E=np.memmap('@BO3@/input/EBOOT.elf',np.uint8,'r'); w=np.frombuffer(E[:0xa00000-0x10000].tobytes(),'>u4').astype(np.int64)
T=[int(x,16) for x in sys.argv[1:]]; op=w>>26; lis=np.nonzero((op==15)&((w>>16&31)==0))[0]
for t in T:
    O=[]
    for hi in {(t+0x8000)>>16&0xffff,t>>16&0xffff}:
        for i in lis[(w[lis]&0xffff)==hi]:
            r=int(w[i]>>21&31)
            for j in range(i+1,min(i+60,len(w))):
                x=int(w[j]); o=x>>26; im=x&0xffff; s=im-65536 if im&0x8000 else im
                if o in (14,32,33,34,36,37,38,40,42,44,48,52,12) and (x>>16&31)==r and (hi<<16)+s==t and o not in (24,): O.append('%x:%s'%(0x10000+4*j,{14:'addi',12:'addic',32:'lwz',36:'stw',34:'lbz',38:'stb',40:'lhz',42:'lha',44:'sth'}.get(o,o)))
                if o==24 and (x>>21&31)==r and (hi<<16|im)==t: O.append('%x:ori'%(0x10000+4*j))
                if o in (14,15,12,32,34,40) and (x>>21&31)==r and (x>>16&31)!=r: break
                if o==18 and not x&1 and 0: break
    print('%x'%t,sorted(set(O)))
