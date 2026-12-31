"""disp.py displacement [from to]: every instruction with this displacement (load, store, addi/addic)"""
import sys,struct; d=int(sys.argv[1],0); a0=int(sys.argv[2],16) if len(sys.argv)>2 else 0x10000; a1=int(sys.argv[3],16) if len(sys.argv)>3 else 0xb00000
E=open('@BO3@/input/EBOOT.elf','rb').read(); o=struct.unpack_from('>Q',E,32)[0]; S=[struct.unpack_from('>2I6Q',E,o+56*i) for i in range(5)]; t=next(s for s in S if s[0]==1 and s[3]<=a0<s[3]+s[5]); b=E[t[2]+a0-t[3]:t[2]+a1-t[3]]
import numpy as np; w=np.frombuffer(b[:len(b)&~3],'>u4'); N={32:'lwz',33:'lwzu',34:'lbz',36:'stw',37:'stwu',38:'stb',40:'lhz',44:'sth',48:'lfs',52:'stfs',58:'ld',62:'std',12:'addic',14:'addi'}
for i in np.nonzero((w&0xffff)==(d&0xffff))[0]:
    x=int(w[i]); op=x>>26
    if op in N: print('%x %s r%d,%d(r%d)'%(a0+4*i,N[op],x>>21&31,d,x>>16&31))
