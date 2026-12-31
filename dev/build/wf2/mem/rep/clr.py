"""clr.py rec..: every clear (1d94) of a picture with the clear colour (1d90), the depth value (1d8c), the colour mask, the target, and whether 1d90 was written since the clear before"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
for rec in sys.argv[1:]:
    try: m=Mem(rec); H=starts(m)
    except Exception as e: print(rec,e); continue
    base,slot=m.h[14],m.h[15]; st=-1; R={}; w=set(); n=0
    print(rec)
    for a,me,V in walk(m,H[0]):
        if isinstance(me,str): break
        r=me&0xffff
        if me&0x20000 : continue
        for i,v in enumerate(V):
            q=r if me&0x10000 and 0 else r+4*i
            R[q]=v; w.add(q)
            if q==0x1d94:
                n+=1; print('  step %2d clear %02x colour %08x %s depth %08x %s mask %08x surface %08x/%08x at %x'%(st,v,R.get(0x1d90,0),'new' if 0x1d90 in w else 'OLD',R.get(0x1d8c,0),'new' if 0x1d8c in w else 'OLD',R.get(0x324,0),R.get(0x210,0),R.get(0x214,0),a)); w=set()
        if r==0x1800:
            q=((V[0]&0xffffff)>>4)-base-slot*96
            if 0<=q<96 and q%2==0: st=q//2
