"""fetch.py rec: what the steps 8, 9 and 12 read: vertex arrays (format, stride, place), index data, sizes in 32/64/128 byte lines, transforms (queue of 24), where it lies"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
rec=sys.argv[1]; m=M(rec); from numba import njit
@njit(cache=True)
def tr(I,q):
    f=np.full(q,-1,np.int64); p=0; n=0
    for x in I:
        h=False
        for k in range(q):
            if f[k]==x: h=True; break
        if not h: f[p]=x; p=(p+1)%q; n+=1
    return n
for st in (8,9,12):
    F=collections.Counter(); L={32:set(),64:set(),128:set()}; IL=set(); nt=0; ni=0; nd=0; il=collections.Counter(); vl=collections.Counter(); seq=0; act=collections.Counter(); prev=None; vj=0; per=[]
    for o in draws(m,(st,)):
        if isinstance(o,tuple) or not o.prim: continue
        I=indices(o); 
        if I is None: continue
        g=o.G; nd+=1; ni+=len(I); t=tr(I.astype(np.int64),24); nt+=t; fmt=g.get(0x1820,0); ia=g.get(0x181c,0); il['main' if fmt&15 else 'chip',fmt]+=len(I)
        a0=(0x30000000 if fmt&15 else 0xc0000000)+ia
        for f,c in o.R:
            for k in range((a0+2*f)>>7,(a0+2*(f+c)-1>>7)+1): IL.add(k)
        u=np.unique(I).astype(np.int64); nl=0
        for k in range(16):
            vf=g.get(0x1740+4*k,0); vo=g.get(0x1680+4*k,0); size=vf>>4&15
            if not size: continue
            stride=vf>>8&255; b=((0x30000000 if vo>>31 else 0xc0000000)+(vo&0x7fffffff))+(g.get(0x173c,0) if 0 else 0); act[(k,'type %d x%d'%(vf&15,size),'stride %d'%stride,'main' if vo>>31 else 'chip')]+=t
            ad=b+(u+g.get(0x1738,0)*0)*stride
            for z in L: L[z].update(np.unique(ad//z).tolist())
            nl+=len(np.unique(ad//64))
        per.append((t,len(I),nl))
    print('step %d: draws %d indices %d transforms %d | index data %d lines of 128 = %.0f KB %s'%(st,nd,ni,nt,len(IL),len(IL)/8,dict(il)))
    print('   vertex data: '+', '.join('%d byte lines %d = %.0f KB'%(z,len(L[z]),len(L[z])*z/1024) for z in L)); print('   arrays (transforms):'); [print('     ',v,k) for k,v in act.most_common(12)]
