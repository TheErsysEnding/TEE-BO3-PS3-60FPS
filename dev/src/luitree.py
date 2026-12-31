"""luitree.py profile thread function[,function..] [depth]: time per picture of everything the thread does below these functions, as a tree (own time + inclusive), running samples only"""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); N,TN,FS=sys.argv[1:4]; DEP=int(sys.argv[4]) if len(sys.argv)>4 else 5; LIM=float(sys.argv[5]) if len(sys.argv)>5 else .03; sys.argv=['x']
import prof,numpy as np
J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index(TN); R=prof.load(N,nt,per).astype(np.int64)[:,4+per*th:4+per*th+per]; k=J['frame_ms']/len(R); T=collections.Counter(); UP=collections.Counter(); A=[int(x,16) for x in FS.split(',')]
for row in R:
    if row[0]>>31: continue
    c=prof.chain(row); c=[prof.fstart(a) for a in c]
    for a in A:
        if a in c:
            j=len(c)-1-c[::-1].index(a); p=c[:j+1][::-1]; UP[(a,)+tuple(c[j+1:j+4])]+=k
            for i in range(1,min(len(p),DEP)+1): T[tuple(p[:i])]+=k
def show(p,ind):
    ch=sorted(((v,q) for q,v in T.items() if len(q)==len(p)+1 and q[:len(p)]==p and v>=LIM),reverse=True)
    print('%s%x %.3f'%('  '*ind,p[-1],T[p]))
    for v,q in ch: show(q,ind+1)
for a in A:
    print('== %x von: '%a+'; '.join('%s %.3f'%('<'.join('%x'%x for x in u[1:]),v) for u,v in sorted(UP.items(),key=lambda x:-x[1]) if u[0]==a and v>.01)); show((a,),0)
