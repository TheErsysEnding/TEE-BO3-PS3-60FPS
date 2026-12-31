"""nat.py profile [ms]: children (natives and helpers) of the script machine gl_loop on the server, per picture; innermost loop counts"""
import sys,os,collections,json
sys.path.insert(0,'@BO3@/src'); os.environ.setdefault('BUILD','bo3zmt34m'); name=sys.argv[1]; lim=float(sys.argv[2]) if len(sys.argv)>2 else 0.02
sys.argv=['x']; import prof, numpy as np
J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); th=J['threads'].index('server'); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); k=J['frame_ms']/len(T)
G=[a for a,n in prof.NV if n.endswith('gl_loop')]; print([hex(x) for x in G]); G=set(G); C=collections.Counter(); P=collections.defaultdict(collections.Counter); tot=0; self_=0
for row in T:
    if int(row[0])>>31: continue
    c=prof.chain(row); i=next((i for i,f in enumerate(c) if f in G),None)
    if i is None: continue
    tot+=1
    if i==0: self_+=1; C['self']+=1; continue
    C[c[i-1]]+=1; P[c[i-1]][' < '.join(prof.nm(x).split(' ')[0] for x in c[:i-1][::-1][:3])]+=1
print('in or below gl_loop %.2f ms per picture, self %.2f'%(tot*k,self_*k))
for f,n in C.most_common(60):
    if n*k<lim: break
    print('%6.3f  %s   |  %s'%(n*k,f if f=='self' else prof.nm(f),'; '.join('%s %.2f'%(a,b*k) for a,b in P[f].most_common(5)) if f!='self' else ''))
