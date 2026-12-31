"""syswait.py name ...: main thread: time in system functions (library or kernel, awake or asleep) outside the job waits, by the last two functions of the game in front of them"""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof
T=[]
for N in A:
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index('main'); R=prof.load(N,nt,per)[:,4+per*th:4+per*th+per]; k=J['frame_ms']/len(R); C=collections.defaultdict(lambda:[0,0]); T.append(C)
    for row in R:
        z=int(row[0])>>31; row=row.copy(); row[0]&=0x7fffffff; pc=int(row[0]); c=prof.chain(row); g=[x for x in c if x<0xdc3700]; 
        if pc>=0xe00000 or z:
            if 0x192ec in g or not g: continue
            C[' <- '.join('%x'%x for x in g[:4])][z]+=k
print('ms je Bild (davon schlafend)   '+'   '.join(A))
for f in sorted(set().union(*T),key=lambda f:-sum(sum(t[f]) for t in T))[:26]: print('  '.join('%5.2f (%.2f)'%(sum(t[f]),t[f][1]) for t in T),'  ',f)
