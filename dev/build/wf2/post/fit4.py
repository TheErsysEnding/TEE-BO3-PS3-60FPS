import sys
from fit2 import *
BD=bench(); D,F=BD; o=dict(cyc2.DEF)
import importlib; sys.path.insert(0,'@BO3@/build/wf2/fpopt'); shp=importlib.import_module('shp')
def show(sel, only=0):
    for s,k,m,L,raw in D:
        if any(k.startswith(a) for a in sel):
            T=shp.text(raw); f=len(F)-1; idx={id(i):j-f for j,i in enumerate(L)}; P=cyc2.pack(L[:-1],o); b=len(cyc2.pack(F[:-1],o)); print('=== %s measured %.2f passes %d'%(k,m,len(P)-b)); prev=[]
            for q,p in enumerate(P):
                j=[idx[id(i)] for i in p.ins]
                if all(x<0 for x in j): prev=[p]+prev; continue
                w=set().union(*[set(x.wr) for x in prev[:1]]); w2=set().union(*[set(x.wr) for x in prev[1:2]]); prev=[p]+prev
                if only and len(p.names)<=2: continue
                print('%s r%s w%s  before %s %s'%('* ' if len(p.names)>2 else '  ',sorted(p.names),sorted(p.wr),sorted(w),sorted(w2)),' | '.join('%d:%s'%(u,T[x] if x>=0 else 'frame') for u,x in zip(p.at,j)))
show(sys.argv[1:] if len(sys.argv)>1 else ['930 old part 3','930 old part 4','1477 old part 5'])
