"""callers.py addr...: branches to a function of the main program, and data words with its address or its descriptor"""
import sys, numpy as np, struct
D=np.memmap('@BO3@/input/EBOOT.elf',np.uint8,'r'); w=np.frombuffer(D[:0xa00000-0x10000].tobytes(),'>u4').astype(np.int64); op=w>>26; L=np.nonzero(op==18)[0]; d=(w[L]&0x3fffffc); d=np.where(d>=0x2000000,d-0x4000000,d); T=0x10000+4*L+np.where(w[L]&2,-(0x10000+4*L),0)+d
B=D[:].tobytes() if len(D)<0x1000000 else D[:0xe10000].tobytes()
for x in sys.argv[1:]:
    t=int(x,16); r=['%x%s'%(0x10000+4*int(i),'' if w[i]&1 else ' (b)') for i in L[T==t]]
    k=struct.pack('>I',t); i=B.find(k); q=[]
    while i>=0 and len(q)<8: q.append('%x'%(i+0x10000)); i=B.find(k,i+1)
    print('%x'%t,'called from',r[:30],len(r),'words',q)
