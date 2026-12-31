"""skcount.py rec: how many draws / triangles / corners of figures (bones) and of others every step has"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *; from tric import fifo
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); T=collections.defaultdict(collections.Counter)
for d in L:
    try: v=int(fifo(sm.indices(d).reshape(-1)))
    except Exception: v=0
    q=T[d.step]; q[d.k+' draws']+=1; q[d.k+' corners']+=v; q[d.k+' tri']+=sum(c for f,c in d.R)//3
print(rec)
for s in sorted(T): print(s,dict(T[s]))
