"""both.py profile fnA [fnB ..]: awake server time with all given functions in the chain (outer to inner), by the direct child of the last one and by the parent"""
import sys,os,collections,json
sys.path.insert(0,'@BO3@/src'); os.environ.setdefault('BUILD','bo3zmt34m'); name=sys.argv[1]; F=[int(x,16) for x in sys.argv[2:]]
sys.argv=['x']; import prof, numpy as np
J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); th=J['threads'].index('server'); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); k=J['frame_ms']/len(T)
C=collections.Counter(); P=collections.Counter(); S=collections.Counter(); n=0
for row in T:
    if int(row[0])>>31: continue
    c=prof.chain(row)
    if not all(f in c for f in F): continue
    n+=1; i=c.index(F[-1]); C[c[i-1] if i else 0]+=1; P[c[i+1] if i+1<len(c) else 0]+=1; S[c[0]]+=1
print('%s %s: %.3f ms'%(name,[hex(f) for f in F],n*k)); 
print(' children:',', '.join('%s %.3f'%(prof.nm(f) if f else 'self',v*k) for f,v in C.most_common(14))); print(' parents:',', '.join('%s %.3f'%(prof.nm(f),v*k) for f,v in P.most_common(24))); print(' own time below:',', '.join('%s %.3f'%(prof.nm(f),v*k) for f,v in S.most_common(20)))
