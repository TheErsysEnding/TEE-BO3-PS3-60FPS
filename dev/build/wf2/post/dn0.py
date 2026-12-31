"""dn0.py: the commands of the first draws of the post-processing, as the game's own function writes them (snapshot r20c)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from t_glow import *
B,nb=lists(); B,nb=lists(); k=0; o=[]
for h,v in cmds(B):
    o.append('%08x'%h+(' '+' '.join('%x'%x for x in v) if v else ''))
    if h&0x3ffff==0x1808 and v and v[0]==0:
        k+=1; print('---- draw',k-1); print(' | '.join(o)); o=[]
        if k==5: break
