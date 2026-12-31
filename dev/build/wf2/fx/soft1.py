"""soft1.py: fade distance (elemDef +0x1f0, times 4 -> byte t1.z) of all sprite elements per material: which materials never need a soft edge"""
import pickle, struct, collections, sys
EL=pickle.load(open('x/elems.pkl','rb')); O=pickle.load(open('x/live.pkl','rb')); info={o[0]:o for o in O}
use=collections.defaultdict(list)
for n,i,a,b,L in EL:
    s,=struct.unpack('>f',b[0x1f0:0x1f4]); q=min(255,max(0,int(4*s)))
    for m in L: use[m].append((q,s,b[0xc8],n,i,a,b[0xbc]>>4&1))
C=collections.Counter(); 
for m,o in info.items():
    u=use[m]; z=sum(q==0 for q,*r in u); C['none' if not u else 'all 0' if z==len(u) else 'mixed' if z else 'all soft']+=1
print(dict(C)); print('types',collections.Counter(b[0xc8] for n,i,a,b,L in EL))
for m,o in sorted(info.items(),key=lambda x:-len(use[x[0]]))[:40]:
    u=use[m]; z=sum(q==0 for q,*r in u); print('%-44s elements %3d, without soft edge %3d, one picture %d, soft values %s'%(o[1][:44],len(u),z,o[4],sorted(collections.Counter(round(s,3) for q,s,*r in u if q).items())[:6]))
print()
for m,o in info.items():
    if 'gel_splat' in o[1] or 'blood' in o[1] or 'spec' in o[1]:
        u=use[m]; print('%x %-40s elements %3d without soft edge %3d, one picture %d | %s'%(m,o[1][:40],len(u),sum(q==0 for q,*r in u),o[4],' '.join('%s#%d:%g%s'%(n.split('/')[-1][:44],i,s,'B' if bl else '') for q,s,t,n,i,a,bl in u if q or bl)[:900]))
