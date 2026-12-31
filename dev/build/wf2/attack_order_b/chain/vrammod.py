"""vrammod.py rec: all surfaces with bones in the memory of the recording: where do list, corners, weights lie?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); T=collections.Counter(); V=collections.Counter(); X=[]
for s,w,b in surfaces(m):
    w=[int(x) for x in w]; b=[int(x) for x in b]; fl=w[5]
    if not fl&0x80: continue
    a=w[10]; loc=lambda v:'main' if v>>31 else 'chip'; idx=('chip' if a>>30==3 else 'main') if fl&0x400 else loc(b[16]); k=(idx,loc(b[13]),loc(b[15])); nv,nt=w[6]>>16,w[6]&0xffff; T[k]+=1; V[k]+=nv
    if 'chip' in k: X.append((nv,nt,hex(s),k,hex(fl),hex(b[13]),hex(b[15]),hex(a)))
print(rec); [print(k,n,'surfaces',V[k],'corners') for k,n in T.items()]
X.sort(reverse=True); print(len(X)); [print(x) for x in X[:25]]
D=collections.Counter()
for d in L:
    if d.k=='SKIN' and d.step in (8,9,14,15,20,31): D[d.step,'chip' if not d.G[0x1680]>>31 else 'main']+=1
print(D)
