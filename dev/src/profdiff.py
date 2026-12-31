"""Compares two profiles by time per picture:  profdiff.py new old thread [incl|self] [min ms]   (env BUILD is set per profile from its .prj)"""
import sys,os,json,collections,subprocess; sys.path.insert(0,'@BO3@/src')
if len(sys.argv)>1 and sys.argv[1]=='one':
    N,TN,W=sys.argv[2:5]; sys.argv=['x']; import prof,numpy as np
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index(TN); R=prof.load(N,nt,per).astype(np.int64); T=R[:,4+per*th:4+per*th+per]; k=J['frame_ms']/len(T); C=collections.Counter(); z=0
    for row in T:
        if row[0]>>31: z+=1; row=row.copy(); row[0]&=0x7fffffff; pre='~'
        else: pre=''
        c=prof.chain(row); c=[prof.fstart(a) for a in c] if c and c[0]!=prof.fstart(c[0]) else c
        if W=='self': C[pre+'%x'%c[0]]+=1
        else:
            for f in set(c): C['%x'%f]+=1
    print(json.dumps(dict(ms=J['frame_ms'],sleep=z*k,c={a:n*k for a,n in C.items()}))); sys.exit()
a,b,TN=sys.argv[1:4]; W=sys.argv[4] if len(sys.argv)>4 else 'incl'; lim=float(sys.argv[5]) if len(sys.argv)>5 else .25
def one(n): J=json.load(open('@BO3@/logs/zm6/%s.prj'%n)); return subprocess.Popen([sys.executable,__file__,'one',n,TN,W],stdout=subprocess.PIPE,env=dict(os.environ,BUILD=J.get('build','bo3zm13l')))
p=[one(a),one(b)]; A,B=[json.loads(x.communicate()[0].decode().strip().split('\n')[-1]) for x in p]
print('%s: Bild %.2f ms (vorher %.2f), schlaeft %.2f (%.2f), arbeitet %.2f (%.2f)'%(TN,A['ms'],B['ms'],A['sleep'],B['sleep'],A['ms']-A['sleep'],B['ms']-B['sleep']))
D=sorted(((A['c'].get(f,0)-B['c'].get(f,0),f) for f in set(A['c'])|set(B['c'])),key=lambda x:-abs(x[0]))
print('\n'.join('%+6.2f ms  %-8s jetzt %5.2f  vorher %5.2f'%(d,f,A['c'].get(f,0),B['c'].get(f,0)) for d,f in D if abs(d)>=lim)[:2600])
