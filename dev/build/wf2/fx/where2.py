from fxlib import *; import fxmat0, numpy as np, mmap
S=snap(); f=open('@BO3@/logs/snap/frame2/frame.cmd','rb'); mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); print(mm[:64].hex(' ',4)); C=collections.Counter(); n=0; ex=[]
for m,name,P,K in fxmat0.rows()[::6]:
    w=[int(x) for x in S.words(m,10)]; nc=w[5]>>4&63; t=S.rd(w[8],32*nc); q=mm.find(t,64,64+0x9f00000); d=q-64+0x30000000-w[8] if q>=0 else None; C[d]+=1; ex.append((name,'%x'%w[8],hex(d) if d is not None else None))
print(C.most_common(20)); print(ex[:20])
# strings
a=S.words(0x137da40+0x28*100,10); s=S.rd(int(a[0]),24); q=mm.find(s,64); print(s,'%x'%int(a[0]),'%x'%(q-64+0x30000000))
