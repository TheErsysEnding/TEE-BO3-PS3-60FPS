"""vf.py: vertex formats and flipbook factors of the effect draws of frame2 / frame3"""
import sys; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/sim','@BO3@/src','@BO3@/build/wf2/fx']
import numpy as np, collections
import sm
for rec in ('frame2','frame3'):
    M=sm.M(rec); D=sm.draws(M,[36]); F=collections.Counter(); print(rec,len(D),'draws')
    fs=collections.Counter(); tot=0
    for d in D:
        G=d.G; fm=[]
        for k in range(16):
            w=G.get(0x1740+4*k,0) if hasattr(G,'get') else G[0x1740//4+k]
            if (w>>4)&15: fm.append((k,w&15,(w>>4)&15,(w>>8)&255,hex(w>>16)))
        F[tuple(fm)]+=1
    for f,n in F.most_common(): print(n,f)
