"""PPU jobs (run by the main thread while it waits and by the helper): time per picture and job function.  ppujobs.py name ..."""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof
T=[]
for N in A:
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); R=prof.load(N,nt,per); k=J['frame_ms']/len(R); C=collections.defaultdict(lambda:[0,0,0])
    for j,t in enumerate(('main','helper')):
        th=J['threads'].index(t)
        for row in R[:,4+per*th:4+per*th+per]:
            z=int(row[0])>>31; row=row.copy(); row[0]&=0x7fffffff; c=[x for x in prof.chain(row) if not 0xdc3700<=x<0xdcfff0]
            if 0x18434 in c:
                i=len(c)-1-c[::-1].index(0x18434)
                if i: C['%x'%c[i-1]][2 if z else j]+=k
    T.append(C); print('%s %.1f ms'%(N,J['frame_ms']),end='   ')
print('\nJob       '+'   '.join('Haupt Helfer (schlaeft)' for _ in A))
for f in sorted(set().union(*T),key=lambda f:-sum(sum(t[f][:2]) for t in T)):
    if sum(sum(t[f][:2]) for t in T)<.1: continue
    print('%-8s '%f+'   '.join('%5.2f %5.2f (%.2f)      '%tuple(t[f]) for t in T))
