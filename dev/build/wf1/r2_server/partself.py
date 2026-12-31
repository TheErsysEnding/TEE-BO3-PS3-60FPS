"""partself.py [thread]: self time per picture of our own parts (address ranges of parts.json of the recording's build), fire / calm, and the hot words"""
import sys, collections, json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['prof.py','x','main']
import numpy as np, prof
th0=A[0] if A else 'main'
J0=json.load(open('@BO3@/build/patch/zm_t34m.parts.json')); RG=[]
for n,q in J0['parts'].items():
    at=q.get('at'); at=int(at,16) if isinstance(at,str) else at
    if at: RG.append((at,at+q['size'],n,{int(v,16) if isinstance(v,str) else v:k for k,v in (q.get('sym') or {}).items()}))
RG.sort()
def times(name):
    J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R)
    th=J['threads'].index(th0); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); wt=T[:,0]>>31!=0; pc=(T[:,0]&0x7fffffff)[~wt]; return collections.Counter({int(p):0 for p in []})+collections.Counter(pc.tolist()),k,T[~wt]
F,kf,TF=times('v20_1'); C,kc,TC=times('v20_0'); out=[]
for a,b,n,s in RG:
    f=sum(v for p,v in F.items() if a<=p<b)*kf; c=sum(v for p,v in C.items() if a<=p<b)*kc
    if f+c>.04:
        # by symbol
        sy=sorted(s); q=collections.Counter()
        for src,k in ((F,kf),(C,kc)):
            for p,v in src.items():
                if a<=p<b:
                    y=[x for x in sy if x<=p]; q[s[y[-1]] if y else '?']+=v*k/2
        out.append((f,c,a,b-a,n,' '.join('%s %.3f'%(x,y) for x,y in q.most_common(6))))
tot=[sum(x[0] for x in out),sum(x[1] for x in out)]
print(th0,'sum %.2f / %.2f'%tuple(tot))
for f,c,a,z,n,q in sorted(out,key=lambda x:-(x[0]+x[1])): print('%.3f / %.3f  %x %5d %-34s %s'%(f,c,a,z,n,q))
