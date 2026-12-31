"""sten.py rec: where is the stencil tested or written? per step: draws with stencil test on, functions, write masks; and all commands around the two stencil clears of the 2D part"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]
for h in H[:1]:
    st=-1; R={}; C=collections.OrderedDict(); order=[]; nd=0
    for a,me,V in walk(m,h):
        if isinstance(me,str): break
        if me==0x20001: continue
        r=me&0xffff
        if r==0x1800:
            q=((V[0]&0xffffff)>>4)-base-slot*96
            if 0<=q<96: st=q//2 if q%2==0 else -(q//2)-1; order.append(('stamp',st,hex(a)))
        if not me&0x20000 or r not in (0x1824,): 
            if not me&0x20000:
                for i,v in enumerate(V): R[r+4*i]=v
        if r==0x1d94: order.append(('clear',hex(V[0]),st,hex(a),'size %x %x fmt %x depth %x'%(R.get(0x200,0),R.get(0x204,0),R.get(0x208,0),R.get(0x214,0))))
        if r==0x1808 and V[0]==0:
            nd+=1; k=(st,R.get(0x328,0),R.get(0x32c,0),R.get(0x330,0),R.get(0x334,0),R.get(0x338,0),R.get(0x33c,0),R.get(0x340,0),R.get(0x344,0),R.get(0xa6c,0),R.get(0xa70,0),R.get(0xa74,0),R.get(0x214,0))
            if k not in C: C[k]=0
            C[k]+=1
            if not order or order[-1][0]!='draws' or order[-1][1]!=k: order.append(['draws',k,0])
            order[-1][2]+=1
    print('step, stencil on, write mask, func, ref, func mask, fail, zfail, zpass | depth func, write, test, depth address : draws')
    for k,v in C.items(): print(k[0],' '.join('%x'%x for x in k[1:9]),'|',' '.join('%x'%x for x in k[9:]),':',v)
    if len(sys.argv)>2:
        for o in order: print(o if o[0]!='draws' else ('draws',o[1][0],' '.join('%x'%x for x in o[1][1:]),o[2]))
