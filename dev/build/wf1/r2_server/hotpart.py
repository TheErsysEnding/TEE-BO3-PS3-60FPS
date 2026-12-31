"""hotpart.py profile part-prefix [thread]: hot instructions inside of one of our parts and of what it calls directly"""
import sys,os,collections,json
sys.path.insert(0,'@BO3@/src'); os.environ.setdefault('BUILD','bo3zmt34m'); name,part=sys.argv[1:3]; ths=sys.argv[3:] or ['server','main','helper']
sys.argv=['x']; import prof, numpy as np
J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R)
for tn in ths:
    th=J['threads'].index(tn); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); C=collections.Counter(); H=collections.Counter(); tot=0
    for row in T:
        if int(row[0])>>31: continue
        c=prof.chain(row); q=[prof.nm(f) for f in c]
        i=[j for j,x in enumerate(q) if part in x]
        if not i: continue
        tot+=1; C[' < '.join(x.split(':')[-1] for x in q[:i[-1]+2])]+=1
        if i[0]==0: H[int(row[0])]+=1
    print('==',tn,'%.3f'%(tot*k)); 
    for a,b in C.most_common(28): print('   %.3f %s'%(b*k,a[:200]))
    print('   hot:',', '.join('%x %.3f'%(a,b*k) for a,b in H.most_common(24)))
