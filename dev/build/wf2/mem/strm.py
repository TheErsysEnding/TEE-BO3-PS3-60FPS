"""strm.py rec from to [draws]: the commands between the begin of step 'from' and the begin of step 'to' (packed), draws only as numbers"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec,s0,s1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; on=False; line=[]; nd=0; seen=[]
def out():
    global line,nd
    if nd: line.append('[%d draws]'%nd); nd=0
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    k=me&0x1ffff
    if k==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96:
            if q%2==0:
                st=q//2; on=(on or st==s0)
                if st==s1 and on: break
            if on: out(); print(' '.join(line)); line=[]; print('=== %s of step %d at %x'%('begin' if q%2==0 else 'end',q//2,a))
            continue
    if not on: continue
    if k==0x1808 and V[0]==0: nd+=1; continue
    if k in (0x1808,0x1824,0x181c,0x1820,0x1714,0x1680,0x1814,0x1810): continue
    if nd: out()
    if k>=0x10000: line.append('CALL' if k==0x20001 else '%x+(%d)'%(k&0xffff,len(V)))
    elif 0xb80<=k<0xba0 or 0x1efc<=k<0x1f80 or k==0x1e9c: line.append('%x(%d)'%(k,len(V)))
    else: line.append('%x=%s'%(k,','.join('%x'%v for v in V[:14])))
    if len(line)>=14: print(' '.join(line)); line=[]
out(); print(' '.join(line))
