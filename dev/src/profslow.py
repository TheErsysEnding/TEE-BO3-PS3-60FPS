"""What is different in the slow pictures of a profile?  profslow.py name thread fast_ms slow_ms [min]  : windows of 100 ms with pictures shorter than fast against windows with pictures longer than slow (functions with everything below)"""
import sys,json,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof,numpy as np
N,TN,FA,SL=A[0],A[1],float(A[2]),float(A[3]); lim=float(A[4]) if len(A)>4 else .4
J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index(TN); R=prof.load(N,nt,per).astype(np.int64); t=R[:,0]/79800.0; g=R[:,3]; T=R[:,4+per*th:4+per*th+per]
WIN=100.0                                  # windows of 100 ms; the counter of the drawing steps gives the number of pictures in them (STEP steps per picture)
STEP=float(np.median([x for x in np.diff([g[k] for k in range(1,len(g)) if g[k]==g[k-1]]) if x>40])) if len(A)<6 else float(A[5]); e=[int(np.searchsorted(t,t[0]+WIN*k)) for k in range(int((t[-1]-t[0])/WIN)+1)]
F=[(a,b,(t[b]-t[a])/((g[b]-g[a])/STEP)) for a,b in zip(e,e[1:]) if g[b]-g[a]>STEP/2]
d=np.array([x[2] for x in F]); print('Schritte je Bild',STEP,'| %d Fenster, ms je Bild:'%len(d),' '.join('%.0f'%x for x in d))
def part(sel):
    C=collections.Counter(); z=0; n=len(sel)
    for a,b,ms in sel:
        k=ms/(b-a)                         # one sample = this share of a picture
        for row in T[a:b]:
            if row[0]>>31: z+=k; row=row.copy(); row[0]&=0x7fffffff
            c=prof.chain(row); c=[prof.fstart(x) for x in c] if c and c[0]!=prof.fstart(c[0]) else c
            for f in set(c): C[f]+=k
    return z/n,{f:v/n for f,v in C.items()}
f=[x for x in F if x[2]<FA]; s=[x for x in F if x[2]>SL]; zf,B=part(f); zs,S=part(s); mf,ms=np.mean([x[2] for x in f]),np.mean([x[2] for x in s])
print('%s: %d schnelle Fenster %.1f ms (schlaeft %.1f), %d langsame %.1f ms (schlaeft %.1f)'%(TN,len(f),mf,zf,len(s),ms,zs))
for x in sorted(set(B)|set(S),key=lambda x:-abs(S.get(x,0)-B.get(x,0))):
    e=S.get(x,0)-B.get(x,0)
    if abs(e)>=lim: print('%+6.2f  %x  langsam %5.2f  schnell %5.2f'%(e,x,S.get(x,0),B.get(x,0)))
