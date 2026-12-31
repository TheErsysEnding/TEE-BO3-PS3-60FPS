import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/src'); import vpheap as H, collections
P=H.load(); L=collections.Counter(len(q[0]) for q in P.values()); print(len(P),'programs, longest',max(L)); print(sorted(L.items())[-8:])
# every 1e9c word with another load position than 0
import glob,struct,os,numpy as np
for p in sorted(glob.glob('@BO3@/build/heap/*.bin')):
    A=np.memmap(p,dtype='>u4',mode='r'); k=np.nonzero((A==0x00081e9c)|(A==0x00041e9c))[0]; v=collections.Counter((int(A[i]),int(A[i+1])) for i in k if i+1<len(A)); print(os.path.basename(p),{('%x'%a,'%x'%b):n for (a,b),n in v.items()})
