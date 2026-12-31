"""near1.py: where do the near plane numbers 3.9375 / 0.0015625 (engine constant 2a) stand in the memory of the snapshots and in the executable"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fpload']; import struct, numpy as np
from snapmem import *
pat=struct.pack('>f',3.9375)
for sn in ('r20c','fire','r20'):
    S=Snap(sn); n=0
    for b,l,m,o in S.R:
        a=np.frombuffer(memoryview(m)[o:o+(l&~3)],'>u4'); i=np.flatnonzero(a==0x407c0000)
        for k in i[:4000]:
            w=[float(x) for x in np.frombuffer(memoryview(m)[o+4*int(k)-16*0:o+4*int(k)+16],'>f4')]
            if n<40: print(sn,'%x'%(b+4*int(k)),['%.7g'%x for x in w]); n+=1
E=open('@BO3@/input/EBOOT.elf','rb').read()
for v in (3.9375,.0015625,2520.,4.,63/64.,1/64.):
    p=struct.pack('>f',v); i=E.find(p); L=[]
    while i>=0 and len(L)<12:
        if i%4==0: L.append('%x'%i)
        i=E.find(p,i+1)
    print('EBOOT',v,L)
