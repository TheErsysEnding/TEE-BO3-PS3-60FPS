"""foreign.py [snap]: materials with a pass that gets the depth copy (14) and a program that is not one of our eight; shared argument lists; sort words"""
import sys
from pool4 import *
OURS={'84eaf22a','f8527630','df736c10','ee56714d','4ca6cd11','bbc1ecdb','b40d2c2a','ba2b94b3'}
def isours(p): n=name(u(p)); return n.startswith('effect_simple.hlsl#') and n.split('#')[1][:8] in OURS
if __name__=='__main__':
    A=collections.defaultdict(set); FT=collections.defaultdict(set); OT=collections.defaultdict(set); units=collections.Counter(); np=0; multi=0; T=collections.Counter()
    for ts,i,q in passes():
        w=u(q,10); n=sum(rd(q+12,4)); h=[k for k in range(n) if u(w[9]+8*k)>>16==0x0501 and u(w[9]+8*k+4)==0x14]
        for k in range(n): T[u(w[9]+8*k)>>16]+=1 if h else 0
        o=isours(w[2])
        if o and not h: print('one of ours without the depth copy', name(u(ts)), i)
        if h:
            np+=1; multi+=len(h)>1
            for k in h: A[w[9]+8*k].add((o,w[2])); units[o,u(w[9]+8*k)&0xffff]+=1
            (OT if o else FT)[ts].add(name(u(w[2])))
    print('passes with the copy',np,'more than one argument',multi,'units (ours, unit)',dict(units)); print('argument places',len(A),'shared by ours and others',sum(len({x for x,_ in s})>1 for s in A.values()),'by several programs',sum(len(s)>1 for s in A.values()))
    print('argument kinds in these passes',{'%x'%k:v for k,v in T.items()})
    GP=pool(6)[0]; S=collections.defaultdict(list)
    for g in GP: S[u(g+24)].append(g)
    for ts in FT:
        for g in S[ts]: print('foreign %-58s'%name(u(g)),'key %08x flags %08x'%(u(g+8),u(g+20)),'set %s'%name(u(ts))[:60],'also ours' if ts in OT else '',[x[:44] for x in FT[ts]])
    print('sets with ours',len(OT),'materials',sum(len(S[t]) for t in OT)); L=[(n,t) for t in OT for n in [t]]; ks=collections.Counter(u(g+8)>>12 for t in OT for g in S[t]); print('key words of the materials of ours',{'%x'%k:v for k,v in ks.items()})
    print('names not ei/ el/:',[name(u(g)) for t in OT for g in S[t] if name(u(g))[:3] not in ('ei/','el/')][:20])
