"""fence_diff.py from to : where does the stream with the part differ from the game's stream at the SAME position of the end of the piece?"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); RNG=[int(x) for x in sys.argv[1:3]]; sys.argv=sys.argv[:1]
from t_fence import *
t=F('r20'); t.stamps=0; g=lambda S:[x for x in nn(S) if not (x[0]==0x1800 and (x[1]&0xffffff)>>4<16)]; n=0; ref=None; dif=[]; own=[]
for w in range(*RNG):
    a,r=t.go('final',w); t.chip(a); S=g(t.S); R,tb,err=strip(S); ref=ref or R
    if R!=ref or err or len(tb)!=1: dif.append((w,len(R),len(ref),len(tb),err[:1],next(((i,[tuple('%x'%y if isinstance(y,int) else y for y in z[:5]) for z in (x,y)]) for i,(x,y) in enumerate(zip(R,ref)) if x!=y),None)))
print(len(dif)); [print(d) for d in dif[:6]]; print([d[0] for d in dif])
