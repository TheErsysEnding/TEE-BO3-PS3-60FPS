"""rq.py snap fn [n]: the records of one function out of redun_<snap>.npy, by cost"""
import sys, os, collections; os.environ['OPENBLAS_NUM_THREADS']='1'; import numpy as np
snap,fn=sys.argv[1],int(sys.argv[2],16); n=int(sys.argv[3]) if len(sys.argv)>3 else 60; R=np.load('@BO3@/build/wf1/r2_server/redun_%s.npy'%snap); ids={int(x):i for i,x in enumerate(R['id'])}; Q=R[R['fn']==fn]; MS=3192e3
print(len(Q),'calls %.3f ms'%(Q['c'].sum()/MS))
def up(r,k=4):
    o=[]
    while k and int(r['parent']) in ids: r=R[ids[int(r['parent'])]]; o.append('%x'%r['fn']); k-=1
    return ' < '.join(o)
for r in Q[np.argsort(-Q['c'])][:n]: print('%7.3f ms %7d instr in %5d wr %4d ch %4d site %x | %s | %s'%(r['c']/MS,r['n'],r['nin'],r['nw'],r['nch'],r['site'],' '.join('%x'%x for x in r['a']),up(r)))
