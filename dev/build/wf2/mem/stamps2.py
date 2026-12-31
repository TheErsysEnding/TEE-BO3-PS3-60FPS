"""stamps2.py rec: all time stamps of the pictures BEFORE the recorded one (complete ones), in the order of time: what comes behind the 3D part (output, 2D, flip)?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); base,slot=m.h[14],m.h[15]; R=0x39d00000; P=[]
for s in range(4):
    b=m.b(R+16*(base+s*96),16*96); w=struct.unpack('>%dI'%(4*96),b); T=[(w[4*i]<<32|w[4*i+1]) for i in range(96)]; P.append(T)
print(rec,'base',base,'slot',slot,[max(T)/1e6 for T in P])
for s in sorted(range(4),key=lambda s:max(P[s])):
    if s==slot: continue
    T=P[s]; L=sorted((t,i) for i,t in enumerate(T) if t); t0=[t for t,i in L if i==16]
    print('slot',s); t0=t0[0] if t0 else L[0][0]
    print('  '+'  '.join('%d%s %.3f'%(i//2,'ab'[i%2],(t-t0)/1e6) for t,i in L if i//2 in (0,1,2,3,4,5,6,7,8,9,10,23,45,46,47)))
