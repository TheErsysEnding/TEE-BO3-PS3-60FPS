"""around.py rec step draw [before] [behind]: every word of the stream around a draw, calls shown as one line"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; S=int(sys.argv[2]); D=int(sys.argv[3]); B=int(sys.argv[4]) if len(sys.argv)>4 else 2; A=int(sys.argv[5]) if len(sys.argv)>5 else 1
m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; nd=0; inside=None
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    r=me&0xffff
    if me==0x20001:
        if st==S and D-B<=nd<=D+A: print('%08x CALL %x'%(a,V[0]))
        inside=V[0]; end=inside; continue
    if inside is not None and 0<=a-end<=16: end=a+4+4*len(V); continue
    inside=None
    if r==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96 and q%2==0: st=q//2; nd=0
    if st==S and D-B<=nd<=D+A: print('%08x %5x %s'%(a,me,' '.join('%08x'%v for v in V[:12])))
    if r==0x1808 and V[0]==0: nd+=1
    if st==S and nd>D+A: break
