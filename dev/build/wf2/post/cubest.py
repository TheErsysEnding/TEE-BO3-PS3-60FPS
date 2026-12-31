"""cubest.py: state of the pass that draws the colour cube (11) and of the colour correction (12): targets and texture units"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; A=sys.argv[1:] or ['frame2']; sys.argv=['x']; from pm import *
for fr in A:
    m=M(fr,None); n=0
    for a,st,kind,G,x in full(m):
        if kind!='DRAW' or not st or st[-1]!=45: continue
        if n in (10,11,12,13,14):
            print(fr,'draw',n,'program %x'%(G.get(0x8e4) or 0),'target',G.get(0x200,0)>>16,G.get(0x204,0)>>16,'fmt %x'%G.get(0x208,0),'A %x'%G.get(0x210,0),'pitch %x'%G.get(0x20c,0),'clip',['%x'%G.get(q,0) for q in (0x8c0,0x8c4)])
            for u in range(16):
                b=0x1a00+32*u
                if G.get(b+12,0)>>31: print('     unit',u,'off %x fmt %x addr %x ctl0 %x ctl1 %x filt %x rect %x ctl3 %x'%(*[G.get(b+4*i,0) for i in range(7)],G.get(0x1840+4*u,0)))
        n+=1
