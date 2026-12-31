"""Who calls a function (own time only)?  who.py name thread fn [depth] [rows]    fn = dcffff for time in the kernel / libraries"""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof
N,T,F=A[0],A[1],int(A[2],16); de=int(A[3]) if len(A)>3 else 4; nr=int(A[4]) if len(A)>4 else 24
J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index(T); R=prof.load(N,nt,per)[:,4+per*th:4+per*th+per]; k=J['frame_ms']/len(R); C=collections.Counter(); P=collections.Counter()
for row in R:
    if int(row[0])>>31: continue
    c=prof.chain(row)
    if c and c[0]==F: d=[x for x in c if x!=F]; C[' < '.join('%x'%x for x in d[:de])]+=k; P['%x'%(int(row[0])&~0xf)]+=k
print('%s %s %x: %.2f ms'%(N,T,F,sum(C.values())))
for a,b in C.most_common(nr): print('  %.3f  %s'%(b,a))
print('  Stellen:',' '.join('%s %.2f'%(a,b) for a,b in P.most_common(10)))
