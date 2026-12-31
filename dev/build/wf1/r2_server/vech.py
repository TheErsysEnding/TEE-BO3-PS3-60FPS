"""vech.py recording [thread]: small vector helpers (96e900..96eb80, 971300..973400, 985600..985a00 ...): time inside them by direct caller"""
import sys, os, json, collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import numpy as np, prof
k=A[0]; th=A[1] if len(A)>1 else 'main'; J=json.load(open(prof.D+k+'.prj')); TH=J['threads']; nt=len(TH); R=prof.load(k,nt,26).astype(np.int64); us=J['frame_ms']/len(R); t=TH.index(th)
P=R[:,4+26*t:4+26*t+26]; sl=P[:,0]>>31==1
H=[(0x96e900,0x96ed00),(0x971300,0x973600),(0x985600,0x985c00),(0x974000,0x986000),(0x94a000,0x94c000)]
def isv(f): return 0x96e800<=f<0x988000
C=collections.Counter(); S=collections.Counter(); F=collections.defaultdict(collections.Counter)
for row in P[~sl]:
    c=[]
    for x in [int(row[0])&0x7fffffff]+[int(y) for y in row[2:26]]:
        f=prof.fstart(x) if 0x10000<=x<0xdd0000 else 0
        if f and (not c or c[-1]!=f): c.append(f)
    if not c: continue
    # the link register helps when the leaf has no frame
    lr=int(row[1]); f=c[0]; S[f]+=1
    if isv(f):
        g=prof.fstart(lr) if 0x10000<=lr<0xdd0000 else 0
        i=1
        q=g if g and g!=f else (c[1] if len(c)>1 else 0)
        while isv(q) and i<len(c)-1: i+=1; q=c[i]
        C[q]+=1; F[q][f]+=1
print(k,th,'in vector helpers together %.3f ms'%(sum(C.values())*us))
for q,n in C.most_common(28): print('  %x helpers %.3f ms, own %.3f : %s'%(q,n*us,S[q]*us,' '.join('%x %.3f'%(f,x*us) for f,x in F[q].most_common(5))))
