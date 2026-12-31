"""regall.py [frame2]: all draws of the recorded picture grouped by step and pixel program: announced registers (1d60) and registers used, instructions, texture reads, shaded pixels (from the simulator's list)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys, collections, json; A=sys.argv[1:] or ['frame2']; sys.argv=['x']; from pm import *; import fpdis
m=M(A[0],None); S=collections.OrderedDict()
for a,st,kind,G,x in full(m):
    if kind!='DRAW': continue
    p=G.get(0x8e4) or 0; c=G.get(0x1d60) or 0; w=(G.get(0x200,0)>>16,G.get(0x204,0)>>16); k=(st[-1] if st else -1,p,c>>24,w,G.get(0x208)); S[k]=S.get(k,0)+1
T=collections.Counter()
P={}
for (st,p,r,w,f),n in S.items():
    if p not in P:
        b=m.rd(0xc0000000+(p&~3),4096)
        try: O,K,Q=fpdis.dec(b,4096); P[p]=(len(O),sum(1 for l in O if ' tex' in l),len(Q),max([-1]+[int(q) if not isinstance(q,int) else q for q in Q])+1 if all(str(q).isdigit() for q in Q) else 0,K)
        except Exception as e: P[p]=(0,0,0,0,str(e)[:20])
for st in sorted({k[0] for k in S}):
    L=[(n,k) for k,n in S.items() if k[0]==st]; h=collections.Counter()
    for n,k in L: h[(k[2],P[k[1]][2])]+=n
    print('step %2d draws %4d  announced/used registers: %s'%(st,sum(n for n,_ in L),' '.join('%d/%d x%d'%(a,b,n) for (a,b),n in h.most_common(9))))
    for n,k in sorted(L,key=lambda x:-x[0])[:0 if len(L)>12 else 12]: print('      %4d draws program %x registers %d target %dx%d fmt %x: instructions %d reads %d used %s'%(n,k[1],k[2],*k[3],k[4] or 0,*P[k[1]][:3]))
