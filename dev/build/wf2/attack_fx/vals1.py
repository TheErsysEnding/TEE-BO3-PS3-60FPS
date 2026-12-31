"""vals1.py: numbers in the finished effect programs of frame2 / frame3, per kind"""
import sys; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src']; sys.argv=['x']
import pickle, collections, fxgen
D='@BO3@/build/wf2/fx/'
for k in (2,3):
    I=pickle.load(open(D+'x/id%d.pkl'%k,'rb')); C=collections.defaultdict(collections.Counter); print('frame',k,len(I))
    for h,(t,v) in I.items():
        r=fxgen.ROLE.get(t)
        C['template'][t]+=1
        if not r: continue
        for i,x in enumerate(r): C[x][tuple(float('%.6g'%q) for q in v[i])]+=1
    for x,c in C.items(): print(x,len(c)); [print('    ',n,q) for q,n in c.most_common(12)]
