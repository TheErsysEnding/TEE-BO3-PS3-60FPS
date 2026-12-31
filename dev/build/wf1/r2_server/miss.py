"""miss.py: time of the misses of the bone table (part attack_fire_pose) in the samples, all threads: everything below look except the table search itself"""
import sys,os,collections,json
sys.path.insert(0,'@BO3@/src'); os.environ.setdefault('BUILD','bo3zmt34m'); names=sys.argv[1:]
sys.argv=['x']; import prof, numpy as np
for name in names:
    J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R)
    for th,tn in enumerate(J['threads']):
        T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); C=collections.Counter(); n=0; tot=0
        for row in T:
            if int(row[0])>>31: continue
            c=[prof.nm(f) for f in prof.chain(row)]
            if not any('attack_fire_pose' in x for x in c): continue
            tot+=1; i=max(j for j,x in enumerate(c) if 'attack_fire_pose' in x); q=[x for x in c[:i+1]]
            t='table'
            for x in q:
                if x.startswith(('630100','630d74')) : t='calc'; break
                if 'store' in x: t='store'; break
                if ':key' in x: t='key'; break
            if t=='table' and '633204' in ' '.join(q): t='parents'
            C[t]+=1
        # originals called directly (not below the part): objects the table refuses are reached through o_hit as well
        if tot: print(name,tn,'%.3f ms in the part and below:'%(tot*k),', '.join('%s %.3f'%(a,b*k) for a,b in C.most_common()))
