"""prints the raw command words of a few neighbouring draws of step 8 (second cascade)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
m=M('hf0'); O=[o for o in draws(m,(8,)) if not isinstance(o,tuple) and o.prim]; k0=int(sys.argv[1]); k1=int(sys.argv[2])
a=O[k0].addr; e=O[k1].addr
n=0
while a<e:
    w=m.u(a)
    if w is None: print('?'); break
    c=w>>18&0x7ff; f=w&3
    if w>>29==1 or f: print('%08x: %08x  %s'%(a,w,'JUMP' if w>>29==1 else 'CALL' if f==2 else 'JUMP')); 
    if w>>29==1: a=m.base+(w&0x1ffffffc); continue
    if f==2 : a+=4; continue
    print('%08x: %08x  %s'%(a,w,' '.join('%08x'%m.u(a+4+4*i) for i in range(c)))); a+=4+4*c
