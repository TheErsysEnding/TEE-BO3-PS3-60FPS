"""ftab.py: the tables of the material constants with 'desaturation' in the snapshot r20c and in the recording of the running session: same order, same contents -> x/addr2.pkl {place in r20c: place in frame2}"""
from fxlib import *; import fxmat0, numpy as np, mmap
S=snap(); H=bytes.fromhex('5daffd11'); f=open('@BO3@/logs/snap/frame2/frame.cmd','rb'); mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); h=struct.unpack('>16I',mm[:64]); n0=h[7]; print('main memory in the recording: %x + %x'%(h[4],n0))
def occ(get,n):
    O=[]; q=get.find(H+b'desaturatio\0')
    while 0<=q<n+64: O.append(q); q=get.find(H+b'desaturatio\0',q+4)
    return O
A=S.arr(0x30000000,0x9f00000); import io
raw=A.tobytes() if A.size<0xa000000 else None
oa=[0x30000000+q for q in occ(raw,len(raw))]; ob=[0x30000000+q-64 for q in occ(mm,n0)]; print(len(oa),len(ob),'places')
T={}
for m,name,P,K in fxmat0.rows():
    w=[int(x) for x in S.words(m,10)]; nc=w[5]>>4&63
    for k in range(nc):
        if S.rd(w[8]+32*k,4)==H: T[w[8]+32*k]=(m,name,w[8],nc,k)
print(len(T),'materials,',sum(a in T for a in oa),'of the places belong to them'); same=0; O={}
for a,b in zip(oa,ob):
    if a in T: m,name,t,nc,k=T[a]; x=S.rd(t,32*nc); y=mm[64+b-32*k-0x30000000:64+b-32*k-0x30000000+32*nc]; same+=x==y; O[a]=b
print('same contents in the same order:',same,'of',len(O),collections.Counter(b-a for a,b in O.items()).most_common(6)); pickle.dump(O,open(D+'x/addr2.pkl','wb'))
