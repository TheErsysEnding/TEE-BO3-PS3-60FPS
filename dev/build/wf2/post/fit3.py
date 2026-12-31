import sys
from fit2 import *
BD=bench(); D,F=BD
def row(o):
    b=cyc2.cyc(F[:-1],o); b1=len(cyc2.pack(F[:-1],o)); out={}
    for s,k,m,L,raw in D:
        if s in ('n1','n2'): P=cyc2.pack(L[:-1],o); out[k]=(m,len(P)-b1,cyc2.cyc(L[:-1],o)-b,sum(len(p.names)>2 for p in P),sum(len(p.wr)>2 for p in P))
    return out
A=row(cyc2.DEF); X=row(dict(cyc2.DEF,mm0=0)); Y=row(dict(cyc2.DEF,mm0=0,mov0=0)); Z=row(dict(cyc2.DEF,mm0=0,onenum=0))
for k in A: print('%-40s measured %6.2f | passes %3d cost %3d  >2 read %d  >2 written %d | MIN/MAX only unit 1: %3d %3d | +MOV: %3d %3d | + two numbers: %3d %3d'%(k[:40],A[k][0],*A[k][1:],X[k][1],X[k][2],Y[k][1],Y[k][2],Z[k][1],Z[k][2]))
