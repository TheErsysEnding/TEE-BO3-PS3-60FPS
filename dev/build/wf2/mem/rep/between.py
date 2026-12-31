"""between.py rec: every command between the end of step 9 (lamp shadows) and the first draw of the depth step: does the game write all registers again that rep_fill changes?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
MY={0x194,0x220,0x208,0x20c,0x210,0x214,0x218,0x21c,0x22c,0x200,0x204,0x8c0,0x8c4,0x324,0x1d90,0x1d94}
for rec in sys.argv[1:]:
    m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; on=False; L=[]; done=False; after={}
    for a,me,V in walk(m,H[0]):
        if isinstance(me,str): break
        r=me&0xffff
        if r==0x1800:
            q=((V[0]&0xffffff)>>4)-base-slot*96
            if 0<=q<96:
                st=q//2
                if q==19: on=True; L=[]; continue
        if on and r==0x1808 and V[0]==0: break
        if on and not me&0x20000:
            for i,v in enumerate(V):
                q=r if 0xb80<=r<0xc00 else r+4*i
                L.append((a,q,v))
    # the clear of the scene is the first 1d94 behind
    k=[i for i,(a,q,v) in enumerate(L) if q==0x1d94][0]; W={}
    for a,q,v in L[:k]: W.setdefault(q,[]).append(v)
    print(rec,'words up to the clear',k); print('   written by the game before its clear:',{('%x'%q):['%x'%v for v in W[q]] for q in sorted(MY) if q in W}); miss=[q for q in sorted(MY) if q not in W]
    print('   not written before it:',['%x'%q for q in miss])
    for q in miss:
        z=[(i-k,'%x'%v) for i,(a,p,v) in enumerate(L) if p==q and i>=k][:2]; print('   %x next written (words behind the clear):'%q,z)
    print('   wait idle (110) behind the clear at',[i-k for i,(a,p,v) in enumerate(L) if p==0x110 and i>k][:3])
