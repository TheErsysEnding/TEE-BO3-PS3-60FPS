import sys,struct,json; sys.path.insert(0,'@BO3@/build/wf2/order'); import snap,collections
import numpy as np
for name in ('r20','fire'):
    m=snap.S(name); X=[]
    for b,l,o in m.R:
        for q in range(0,l,0x400000):
            n_=min(0x400010,l-q); A=np.frombuffer(m.d,'>u2',n_//2,o+q); n=A[0::2]; one=A[1::2]; i=np.nonzero((one[:-2]==1)&(n[:-2]>0)&(n[:-2]<60)&(n[1:-1]==36*n[:-2].astype(int)))[0]; X+=[b+q+4*int(z)-44 for z in i]
    ok=[x for x in X if 0x1900000<=m.u(x)<0x1c00000]; print(name,len(X),'with a surface pointer into fd',len(ok),[(hex(x),hex(m.u(x)),hex(m.u(x+4))) for x in ok[:6]])
    # pointers to surfaces of a figure in words: who points at fd+entry?
