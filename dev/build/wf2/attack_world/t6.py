"""every place of the executable that could load a vertex program: data words x1e9c / x1ea0 / b80, code lis+ori / li"""
import sys,struct,collections; sys.path[:0]=['@BO3@/src','@BO3@/src/layout']
d=open('@BO3@/input/EBOOT.elf','rb').read()
ph=[struct.unpack_from('>IIQQQQQQ',d,struct.unpack_from('>Q',d,32)[0]+56*i) for i in range(struct.unpack_from('>H',d,56)[0])]
print([(hex(p[3]),hex(p[5])) for p in ph if p[0]==1])
def va(o):
    for p in ph:
        if p[0]==1 and p[2]<=o<p[2]+p[5]: return p[3]+o-p[2]
W=memoryview(d)[:len(d)//4*4].cast('I')
import numpy as np
A=np.frombuffer(d[:len(d)//4*4],'>u4')
for m in (0x1e9c,0x1ea0,0xb80):
    k=np.nonzero(((A&0xfffc)==m)&((A&3)==0)&((A>>29)==0)&(((A>>18)&0x7ff)>=1)&(((A>>18)&0x7ff)<=64)&((A>>16&3)==0))[0]
    print('data %x:'%m,len(k),[('%x'%(va(4*i) or 0),'%08x'%A[i],'%08x %08x'%(A[i+1],A[i+2])) for i in k[:24]])
# code: any D-form instruction with the immediate 1e9c / 1ea0 (addi/ori/li)
for m in (0x1e9c,0x1ea0):
    k=np.nonzero(((A&0xffff)==m)&np.isin(A>>26,(14,24,15,25)))[0]; print('code %x:'%m,[('%x'%(va(4*i) or 0),'%08x'%A[i]) for i in k][:40])
