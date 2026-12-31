"""cloud.py rec: the rain draws (6144 indices): vertex and index buffers, matrices, constants, vertex data"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; R={}; C={}; k=0; idx=0; f=lambda v: struct.unpack('>f',struct.pack('>I',v))[0]
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    r=me&0xffff
    if me==0x20001: continue
    if r==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96 and q%2==0: st=q//2; k=0
    if r==0x1efc:
        for i,v in enumerate(V[1:]): C[4*V[0]+i]=v
        continue
    if r==0x1824: idx+=sum((v>>24)+1 for v in V); continue
    if r==0x1808:
        if V[0]: idx=0
        else:
            if st==36 and idx==6144:
                g=lambda n: [round(f(C.get(4*n+i,0)),5) for i in range(4)]
                print(rec,'draw',k,'index %x'%R.get(0x181c,0),'attributes',{i:(hex(R.get(0x1680+4*i,0)),hex(R.get(0x1740+4*i,0))) for i in range(16) if R.get(0x1740+4*i,2)!=2},'blend %x %x %x'%(R.get(0x310,0),R.get(0x314,0),R.get(0x318,0)))
                for n in (0x178,0x179,0x17a,0x17b,0x184,0x185,0x186,0x187,0x18c,0x18d,0x18e,0x18f,0x190,0x191,0x192): print('   c%x'%n,g(n))
            k+=1
        continue
    if not me&0x20000:
        for i,v in enumerate(V): R[r+4*i]=v
