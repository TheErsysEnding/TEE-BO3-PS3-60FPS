import sys; sys.path.insert(0,'@BO3@/build/wf2/fpload'); from snapmem import Snap; import struct, numpy as np, collections
S=Snap('fire'); print('*e0be58 = %x'%S.u32(0xe0be58), '%x'%S.u32(0x2430000+29684))
m,o=S.find(0x10000); w=np.frombuffer(m[o:o+0x30c0000],'>u4')
k=np.nonzero((w>=0x19d0000)&(w<=0x19d7a40))[0]; print(len(k)); C=collections.Counter(int(w[i]) for i in k)
for v,c in sorted(C.items())[-60:]: print('%x'%v,c,' '.join('%x'%(0x10000+4*int(i)) for i in k[w[k]==v][:6]))
m,o=S.find(0x30000000); w2=np.frombuffer(m[o:o+0x9f00000],'>u4'); k=np.nonzero((w2>=0x19d7400)&(w2<0x19d7a30))[0]; print('in 30..',len(k),['%x:%x'%(0x30000000+4*int(i),w2[i]) for i in k[:40]])
