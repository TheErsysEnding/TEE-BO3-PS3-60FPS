"""Direct calls of a function in program order with their time in several profiles:  order.py fn thread name [name ...]"""
import sys,json,collections,subprocess,os,struct; sys.path.insert(0,'@BO3@/src')
if sys.argv[1]=='one':
    N,TN,F=sys.argv[2:5]; F=int(F,16); sys.argv=['x']; import prof
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index(TN); R=prof.load(N,nt,per)[:,4+per*th:4+per*th+per]; k=J['frame_ms']/len(R); C=collections.Counter(); Z=collections.Counter()
    for row in R:
        z=int(row[0])>>31; w=[int(row[0])&0x7fffffff]+[prof.back(int(x)) for x in row[2:] if x]; q=[prof.fstart(x) for x in w]
        if F in q:
            i=len(q)-1-q[::-1].index(F); a=w[i]-4 if i else 0; C['%x'%a]+=k; Z['%x'%a]+=k*z
    print(json.dumps(dict(ms=J['frame_ms'],c=C,z=Z))); sys.exit()
F,T,N=sys.argv[1],sys.argv[2],sys.argv[3:]
P=[subprocess.Popen([sys.executable,__file__,'one',n,T,F],stdout=subprocess.PIPE,env=dict(os.environ,BUILD=json.load(open('@BO3@/logs/zm6/%s.prj'%n)).get('build','bo3zm13l'))) for n in N]; L=[json.loads(p.communicate()[0].decode().strip().split('\n')[-1]) for p in P]
E=open('@BO3@/input/EBOOT.elf','rb').read()
def tgt(a):
    w=struct.unpack_from('>I',E,a-0x10000)[0]
    return '%x'%((a+((w&0x3fffffc)^0x2000000)-0x2000000)&0xffffffff) if w>>26==18 else 'indirekt'
print('Aufruf   Ziel     '+' '.join('%14s'%('%s %.1f'%(n,l['ms'])) for n,l in zip(N,L))+'   (davon schlafend)')
for a in sorted(set().union(*[l['c'] for l in L]),key=lambda x:int(x,16)):
    v=[l['c'].get(a,0) for l in L]
    if max(v)<.05: continue
    print('%-8s %-8s '%(a,tgt(int(a,16)) if a!='0' else 'selbst')+' '.join('%8.2f (%.2f)'%(x,l['z'].get(a,0)) for x,l in zip(v,L)))
print('Summe             '+' '.join('%8.2f (%.2f)'%(sum(l['c'].values()),sum(l['z'].values())) for l in L))
