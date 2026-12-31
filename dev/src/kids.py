"""Direct children of functions in two profiles (ms per picture):  kids.py new old thread fn[,fn...] [min]     '+' = own time; "~" part of it asleep"""
import sys,json,collections,subprocess,os; sys.path.insert(0,'@BO3@/src')
if sys.argv[1]=='one':
    N,TN,F=sys.argv[2:5]; F=[int(x,16) for x in F.split(',')]; sys.argv=['x']; import prof
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index(TN); R=prof.load(N,nt,per)[:,4+per*th:4+per*th+per]; k=J['frame_ms']/len(R); C={f:collections.Counter() for f in F}; Z={f:collections.Counter() for f in F}
    own=lambda a:0xdc3700<=a<0xdc7d00
    for row in R:
        z=int(row[0])>>31; row=row.copy(); row[0]&=0x7fffffff; c=[prof.fstart(int(a)) for a in prof.chain(row)]; c=[a for a in c if not own(a)] or c
        for f in F:
            if f in c:
                i=len(c)-1-c[::-1].index(f); n='%x'%c[i-1] if i else '+'; C[f][n]+=k
                if z: Z[f][n]+=k
    print(json.dumps(dict(ms=J['frame_ms'],c={'%x'%f:C[f] for f in F},z={'%x'%f:Z[f] for f in F}))); sys.exit()
a,b,T,F=sys.argv[1:5]; lim=float(sys.argv[5]) if len(sys.argv)>5 else .2
P=[subprocess.Popen([sys.executable,__file__,'one',n,T,F],stdout=subprocess.PIPE,env=dict(os.environ,BUILD=json.load(open('@BO3@/logs/zm6/%s.prj'%n)).get('build','bo3zm13l'))) for n in(a,b)]; A,B=[json.loads(p.communicate()[0].decode().strip().split('\n')[-1]) for p in P]
for f in F.split(','):
    x,y=A['c'][f],B['c'][f]; print('%s: %.2f gegen %.2f ms (Bild %.2f / %.2f)'%(f,sum(x.values()),sum(y.values()),A['ms'],B['ms']))
    for n in sorted(set(x)|set(y),key=lambda n:-abs(x.get(n,0)-y.get(n,0))):
        d=x.get(n,0)-y.get(n,0)
        if abs(d)>=lim: print('   %+5.2f  %-7s %5.2f  %5.2f   schlaeft %.2f / %.2f'%(d,n,x.get(n,0),y.get(n,0),A['z'][f].get(n,0),B['z'][f].get(n,0)))
