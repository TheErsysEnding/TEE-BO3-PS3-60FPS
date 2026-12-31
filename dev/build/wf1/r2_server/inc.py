"""inc.py profile fn [fn ..]: awake inclusive and own time per picture of functions on all threads"""
import sys,os,collections,json
sys.path.insert(0,'@BO3@/src'); os.environ.setdefault('BUILD','bo3zmt34m'); names=sys.argv[1].split(','); F=[int(x,16) for x in sys.argv[2:]]
sys.argv=['x']; import prof, numpy as np
for name in names:
    J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R); I=collections.defaultdict(collections.Counter); S=collections.defaultdict(collections.Counter)
    for th,tn in enumerate(J['threads']):
        if tn not in('main','server','helper'): continue
        T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64)
        for row in T:
            if int(row[0])>>31: continue
            c=prof.chain(row); s=set(c)
            for f in F:
                if f in s: I[f][tn]+=1
                if c[0]==f: S[f][tn]+=1
    print(name,'%.2f ms'%J['frame_ms'])
    for f in F: print('   %-40s'%prof.nm(f),'  '.join('%s %.3f (own %.3f)'%(t,I[f][t]*k,S[f][t]*k) for t in ('main','server','helper')))
