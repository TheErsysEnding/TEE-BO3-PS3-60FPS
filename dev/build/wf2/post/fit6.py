"""fit6.py: which combination of the doubtful rules explains the 17 forms of the edge smoothing (and keeps the 31 forms of the colour correction right)?"""
import sys, itertools
from fit2 import *
K=['mm0','cmp0','mad0','add0','regs','wr','mov0','dp0','scale0','sat0','txw','onenum']; R=[]
for v in itertools.product((0,1),repeat=len(K)):
    o=dict(cyc2.DEF); o.update(zip(K,v)); c=sum(abs(x-cyc2.cyc(L,o))>.3 for _,x,L,_ in CCV)
    if c>2: continue
    f=[x-cyc2.cyc(L,o) for _,x,L,_ in FXV]; m=sorted(f)[len(f)//2]; e=sum(abs(x-m) for x in f); R.append((e,m,c,v,f))
R.sort(key=lambda r:r[0])
print(K)
for e,m,c,v,f in R[:14]: print('%.1f offset %.2f cc %d'%(e,m,c),v,' '.join('%.1f'%(x-m) for x in f))
