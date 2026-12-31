"""Own time of all functions summed over the threads main, server, helper (ms per picture):  selfsum.py name [name2] [rows]"""
import sys,json,collections,subprocess,os; sys.path.insert(0,'@BO3@/src')
if sys.argv[1]=='one':
    N=sys.argv[2]; sys.argv=['x']; import prof,numpy as np
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); R=prof.load(N,nt,per); k=J['frame_ms']/len(R); C=collections.Counter()
    for t in('main','server','helper'):
        i=J['threads'].index(t)
        for v in R[:,4+per*i]:
            v=int(v)
            if not v>>31: C['%s %x'%(t,prof.fstart(prof.back(v)))]+=k
    print(json.dumps(dict(ms=J['frame_ms'],c=C))); sys.exit()
A=[a for a in sys.argv[1:] if not a.isdigit()]; n=int(([a for a in sys.argv[1:] if a.isdigit()] or [45])[0])
P=[subprocess.Popen([sys.executable,__file__,'one',a],stdout=subprocess.PIPE,env=dict(os.environ,BUILD=json.load(open('@BO3@/logs/zm6/%s.prj'%a)).get('build','bo3zm13l'))) for a in A]; L=[json.loads(p.communicate()[0].decode().strip().split('\n')[-1]) for p in P]
S=[collections.defaultdict(lambda:[0,0,0]) for _ in L]
for s,j in zip(S,L):
    for a,v in j['c'].items(): t,f=a.split(); s[f][('main','server','helper').index(t)]+=v
print('Bild',[round(j['ms'],2) for j in L]); print('Funktion   '+'   '.join('%-6s summe  main  serv  help'%a for a in A))
for f in sorted(S[0],key=lambda f:-sum(S[0][f]))[:n]: print('%-9s '%f+'   '.join('       %5.2f %5.2f %5.2f %5.2f'%(sum(s[f]),*s[f]) for s in S))
