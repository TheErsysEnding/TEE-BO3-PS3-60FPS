"""fxdef6.py: draws of frame2 and frame3 (step 36, 31, 41) with effect programs: texture -> materials -> elements; are the two pictures equal in the vertices, is f 0"""
from fxlib import *; import fxmat0
S=snap(); EL=pickle.load(open(D+'x/elems.pkl','rb')); R=fxmat0.rows(); TX=collections.defaultdict(set); NM={}
for r in R:
    w=[int(x) for x in S.words(r[0],10)]; NM[r[0]]=r[1]
    for k in range(((w[8] or w[9])-w[7])//24 if w[7] else 0):
        d=struct.unpack('>6I',S.rd(w[7]+24*k,24))
        if S.ok(d[3],8): TX[S.u32(d[3]+4)].add(r[0])
EM=collections.defaultdict(list)
for n,i,a,b,L in EL:
    for m in L: EM[m].append((b[0xbc],b[0xbd],b[0xbe],b[0xbf],b[0xc0],b[0xc1],b[0xc8],n))
for k in (2,3):
    J=json.load(open(D+'x/mk%d.json'%k)); seen=set()
    for st,no,h,n,wh,one,f0,t2,t0,w,hh in J['draws']:
        if st!=36: continue
        m=TX.get(int(t0,16),set()); f=collections.Counter((hex(e[0]),e[2]) for x in m for e in EM[x]); key=(t0,one,f0)
        if key in seen: continue
        seen.add(key); print('frame',k,'draw',no,h[:8],n,'equal' if one else 'DIFFERENT','f0' if f0 else 'f>0',t0,'%dx%d'%(w,hh),[NM[x] for x in m][:3],dict(f))
