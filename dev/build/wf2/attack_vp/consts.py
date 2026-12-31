"""which constants do the programs of the map read, which of them come with the program itself?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/vp')
from vplib import *; from vpx import decode
from scanall import findall
src=sys.argv[1] if len(sys.argv)>1 else 'heap'
s=Mem().heap() if src=='heap' else Mem().snap(src) if '/' not in src else Mem().cmd(src)
P=findall(s); U=collections.defaultdict(list); own=collections.defaultdict(set); low=collections.defaultdict(set)
for a,p in P.items():
    lit={k>>2 for k in p[1]}; 
    for k in lit: own[k].add(a)
    for w in p[0]:
        i=decode(w)
        for q in i.src:
            if q is not None and q.t=='c':
                if q.r not in lit or i.ix: U[q.r,bool(i.ix)].append(a)
print(len(P),'programs')
print('external constants read (index: number of programs):')
print(' '.join('%d%s:%d'%(k,'*' if ix else '',len(set(v))) for (k,ix),v in sorted(U.items())))
print('own constants (index: programs):',' '.join('%d:%d'%(k,len(v)) for k,v in sorted(own.items())))
for k in sorted(k for k in U if k[0]<376): print(k, ['%x'%a for a in sorted(set(U[k]))][:20])
