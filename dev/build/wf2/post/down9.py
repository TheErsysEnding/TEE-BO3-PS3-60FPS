"""down9.py: where do the pixel programs lie that the chip runs (8e4): own memory or main memory, alignment"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys, collections; sys.argv=['x']; from pm import *
for rec in ('frame2',):
    m=M(rec,None); al=collections.Counter(); S={}
    for a,st,kind,G,x in full(m):
        if kind=='DRAW':
            p=G.get(0x8e4) or 0; al[p&3, (p&~3)>>20, (p&~3)%128]+=1
            if st and st[-1]==45: S.setdefault(p,0); S[p]+=1
    print(rec, sorted(al.items(), key=lambda t:-t[1])[:16]); print('step 45:', [hex(p) for p in S])
