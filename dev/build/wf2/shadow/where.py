"""where.py: main memory areas of the position arrays and index lists read by the steps 8, 9, 12 (and by 14..19, 31 for comparison) in frame1, frame2, frame3"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
def run(rec,steps):
    m=M(rec); V=collections.Counter(); X=collections.Counter(); S=set()
    for o in draws(m,steps):
        if isinstance(o,tuple) or not o.prim: continue
        g=o.G; vf=g.get(0x1740,0); vo=g.get(0x1680,0); st=vf>>8&255; I=indices(o)
        if I is None or not len(I): continue
        a=(vo&0x7fffffff)+int(I.min())*st; b=(vo&0x7fffffff)+(int(I.max())+1)*st
        for k in range(a>>16,(b-1>>16)+1): V[('m' if vo>>31 else 'c',k)]+=1
        f=g.get(0x1820,0); ia=g.get(0x181c,0)
        for q,c in o.R:
            for k in range(ia+2*q>>16,(ia+2*(q+c)-1>>16)+1): X[('m' if f&15 else 'c',k)]+=1
        S.add((vo,st))
    return V,X,S
def runs(K):
    O=[]
    for t in 'mc':
        L=sorted(k for x,k in K if x==t); i=0
        while i<len(L):
            j=i
            while j+1<len(L) and L[j+1]<=L[j]+2: j+=1
            O.append('%s%x..%x (%d KB)'%(t+':',L[i]<<16,(L[j]+1)<<16,64*(L[j]+1-L[i]))); i=j+1
    return O
for st in ((8,9),(12,),(14,15,16,17,18,19)):
    AV,AX=set(),set()
    for rec in ('frame2','frame3'):
        V,X,S=run(rec,st); AV|=set(V); AX|=set(X); print(rec,st,'array starts',len(S),'position blocks of 64 KB',len(V),'index blocks',len(X))
    print('  positions:',len(AV)*64,'KB in',len(runs(AV)),'areas:',' '.join(runs(AV))[:1500]); print('  indices:',len(AX)*64,'KB in',len(runs(AX)),'areas:',' '.join(runs(AX))[:1200])
