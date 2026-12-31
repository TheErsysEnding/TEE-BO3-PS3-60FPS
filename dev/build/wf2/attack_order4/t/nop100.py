"""nop100.py: which data does the game itself give the chip's method 0x100 (no operation) in the recorded pictures?"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/shadow'); import sm
for rec in ('frame2','frame3','frame1'):
    m=sm.M(rec); C=collections.Counter(); T=collections.Counter()
    for h in sm.frame_start(m):
        for a,me,V in sm.walk(m,h):
            if isinstance(me,str): break
            x=me&0xffff
            if me!=0x20001: T['m%x'%x]+=1
            if me!=0x20001 and (x==0x100 or (not me>>16 and x<0x100<=x+4*len(V)-4)): C[(hex(me),V[:4])]+=1
    print(rec,'method 100:',C.most_common(20)); print('  low methods',sorted((k,v) for k,v in T.items() if int(k[1:],16)<0x200))
