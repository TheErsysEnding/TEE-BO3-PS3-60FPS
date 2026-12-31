"""statistics over all vertex programs in a snapshot: which instruction forms the game's compiler uses"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_vp/src_vp')
from vplib import *; from vpdis import dec, VO, SO
import re, numpy as np, hashlib
def findall(s, lo=0x30000000, hi=0x39f00000):
    """all program blocks {address: (W,C,O,n)}"""
    P={}
    for b,l,m,o in s.rng:
        if not lo<=b<hi: continue
        key=bytes.fromhex('00081e9c0000000000000000'); k=m.find(key,o,o+l)
        while k>=0:
            a=b+k-o; p=parse_block(s.u,a) if a%4==0 else None
            if p and p[0]: P[a]=p
            k=m.find(key,k+4,o+l)
    return P
if __name__=='__main__':
    s=Mem().heap() if sys.argv[1]=='heap' else Mem().snap(sys.argv[1]); P=findall(s); print(len(P),'programs,',len({tuple(p[0])+tuple(sorted(p[1].items())) for p in P.values()}),'different')
    V=collections.Counter(); S=collections.Counter(); X=collections.Counter(); ex={}
    for a,p in P.items():
        for i,w in enumerate(p[0]):
            vo,so=w[1]>>22&31,w[1]>>27&31; vt=w[0]>>15&63; st=w[3]>>7&63; dst=w[3]>>2&31; vres=w[0]>>30&1; t=dec(w)[0]
            V[VO[vo] if vo<len(VO) else vo]+=1; S[SO[so] if so<len(SO) else so]+=1
            f=[]
            if vo and so: f.append('both:'+('v->out ' if vres and dst!=31 else 'v->R ')+('s->out' if not vres and dst!=31 else 's->R'))
            if so==1: f.append('scalar MOV '+('with '+VO[vo] if vo else 'alone'))
            if vo and vres and dst!=31 and vt!=63: f.append('vector to out+R')
            if so and not vres and dst!=31 and st!=63: f.append('scalar to out+R')
            if w[0]>>13&1: f.append('cond')
            if w[0]>>26&1: f.append('sat bit26')
            if w[0]>>27&1: f.append('bit27')
            if w[0]>>28&1: f.append('bit28')
            if w[0]>>29&1: f.append('bit29')
            if w[0]>>31&1: f.append('bit31')
            if w[0]>>14&1: f.append('cc write bit14')
            if w[0]>>24&3: f.append('bits24/25 %d'%(w[0]>>24&3))
            if so in (8,9,10,11,17,18): f.append('branch %s bit %d val %d cond %d'%(SO[so],w[3]>>23&31,w[3]>>28&1,w[0]>>10&7))
            if vo in (2,4,3) and so>1: f.append('pair %s+%s'%(VO[vo],SO[so]))
            if w[3]>>1&1: f.append('indexed')
            for x in f: X[x]+=1; ex.setdefault(x,(a,i,t))
    print(V.most_common()); print(S.most_common())
    for x,n in X.most_common(): print('%6d %-32s e.g. %x:%d %s'%((n,x)+ex[x]))
    L=collections.Counter(len(p[0]) for p in P.values()); print(sorted(L.items()))
    M=collections.Counter(tuple((hex(x),hex(v)) for x,v in p[2] if x not in (0x1e9c,0x1ea0,0x1ff0)) for p in P.values()); print(M)
