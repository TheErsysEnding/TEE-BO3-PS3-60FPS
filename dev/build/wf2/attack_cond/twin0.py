import sys, struct, collections, numpy as np; sys.dont_write_bytecode = True; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import chk
from chk import *
chk.D='@BO3@/build/wf2/attack_cond/out/b/'; snap('r20'); a,e,end,nw,m=walk('Dold','r20','1b7e510',29,0x1a8ac80); r,x=group(a,e); by={v[1]:k for k,v in r.items()}
def rd(ad,n):
    for b,l,o in V_.REG:
        if b<=ad<b+l: return np.array(V_.mm[o+ad-b:o+ad-b+n])
TAB=0x34c74410; t=rd(TAB,96*31345).view('>u4').reshape(-1,24).astype(np.int64)
S=[[int(q.split('.')[0],16) for q in l.split()] for l in open('@BO3@/build/wf2/attack_cond/out/surf_r20.txt')]
good=0; n=0; ex=[]; bases=collections.Counter()
fl=lambda a: np.frombuffer(np.asarray(a).astype('>u4').tobytes(),'>f4').astype(float)
for i,g,b in S:
    k=by.get(b+g)
    if k is None: continue
    d=a[k]; n+=1; idx=np.concatenate([rd(0x30000000+q,2*c).view('>u2') for q,c in d['ind']]).astype(int); pos=d['st'][0x1680]&0x7fffffff; f=d['st'][0x1740]
    bases[(d['ind'][0][0]-2*int(t[i,15]), pos-int(t[i,7]), hex(f), d['st'][0x1680]>>31)]+=1
    p=rd(0x30000000+pos,16*(idx.max()+1)).view('>f4').reshape(-1,4)[idx,:3]; lo,hi=fl(t[i,4:7]),fl(t[i,8:11])
    if (p.min(0)>=lo-1).all() and (p.max(0)<=hi+1).all(): good+=1
    elif len(ex)<4: ex.append((i,k,p.min(0).tolist(),p.max(0).tolist(),lo.tolist(),hi.tolist()))
print(n,good,bases.most_common(8)); [print(x) for x in ex]
print('max surface drawn',max(s[0] for s in S), [hex(v) for v in t[max(s[0] for s in S)].tolist()])
for i in (0,1,2,5000,6000,8000,10000,20000): print(i,' '.join('%08x'%v for v in t[i].tolist()))
