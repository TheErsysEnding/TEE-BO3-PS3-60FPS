import sys,struct,json; sys.path.insert(0,'@BO3@/build/wf2/order'); import snap,collections
import numpy as np
for name in ('r20','fire'):
    m=snap.S(name); print(name,[(hex(a),hex(l)) for a,l,o in m.R]); pat=m.arr(0x2552200+0x11c,3).tobytes(); print('origin',struct.unpack('>3f',pat))
    H=[]
    for b,l,o in m.R:
        k=m.d.find(pat,o,o+l)
        while k>=0 and len(H)<4000: H.append(b+k-o); k=m.d.find(pat,k+4,o+l)
    print(len(H),collections.Counter(h>>12 for h in H).most_common(8)); print([hex(h) for h in H[:20]])
    X=[]
    for b,l,o in m.R:
        if b>=0x30000000: continue
        A=np.frombuffer(m.d,'>u2',l//2,o); n=A[0::2]; one=A[1::2]; i=np.nonzero((one[:-1]==1)&(n[:-1]>0)&(n[:-1]<60)&(n[1:]==36*n[:-1].astype(int)))[0]; X+=[b+4*int(q)-44 for q in i]
    print(len(X),[hex(x) for x in X[:10]]); ok=[x for x in X if 0x1900000<=m.u(x)<0x1c00000]; print('with a surface pointer into fd',len(ok),[(hex(x),hex(m.u(x)),hex(m.u(x+4))) for x in ok[:6]])
