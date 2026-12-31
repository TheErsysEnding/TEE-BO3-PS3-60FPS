"""poolmax.py rec...: highest address inside the per-picture command memory (pool) that the recorded picture walks through"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
for rec in sys.argv[1:]:
    m=M(rec); 
    for h in frame_start(m):
        mx={}; n=0
        for a,me,V in walk(m,h):
            n+=1
            for b in (0x384d6500,0x380d4500):
                if b<=a<b+0x3c0000: mx[b]=max(mx.get(b,0),a-b)
        print(rec,hex(h),n,{hex(k):hex(v) for k,v in mx.items()})
