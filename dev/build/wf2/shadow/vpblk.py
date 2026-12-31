import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
m=M('frame1')
for a in (0x304e7950,):
    for x,me,V in walk(m,a):
        if isinstance(me,str): print('%08x'%x,me); break
        print('%08x: %05x  %s'%(x,me,' '.join('%08x'%v for v in V)))
        if x>a+0x200: break
import collections; C=collections.Counter()
for o in draws(m,(8,9,12)):
    if not isinstance(o,tuple) and o.prim: C[(o.step,'%x'%o.vp)]+=1
print(C)
