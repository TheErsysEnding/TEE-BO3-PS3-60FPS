"""lisr.py from to: all addresses in a range that the main program builds with lis + signed offset (within 30 instructions)"""
import sys, numpy as np, collections
E=np.memmap('@BO3@/input/EBOOT.elf',np.uint8,'r'); w=np.frombuffer(E[:0xa00000-0x10000].tobytes(),'>u4').astype(np.int64); a0,a1=int(sys.argv[1],16),int(sys.argv[2],16)
op=w>>26; lis=np.nonzero((op==15)&((w>>16&31)==0))[0]; R=collections.defaultdict(list)
for i in lis:
    hi=int(w[i]&0xffff)<<16
    if not a0-0x10000<=hi<=a1+0x10000: continue
    r=int(w[i]>>21&31)
    for j in range(i+1,min(i+40,len(w))):
        x=int(w[j]); o=x>>26; im=x&0xffff; s=im-65536 if im&0x8000 else im
        if o in (12,14,32,33,34,36,37,38,40,42,44,48,52) and (x>>16&31)==r and a0<=hi+s<a1: R[hi+s].append('%x'%(0x10000+4*j))
        if o==24 and (x>>21&31)==r and a0<=(hi|im)<a1: R[hi|im].append('%x'%(0x10000+4*j))
        if o in (14,15,12,32,34,40) and (x>>21&31)==r and (x>>16&31)!=r: break
for k in sorted(R): print('%x'%k,len(R[k]),' '.join(R[k][:8]))
