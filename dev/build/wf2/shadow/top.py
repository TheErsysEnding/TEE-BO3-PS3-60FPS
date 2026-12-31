"""top.py rec first last: the main command list (written by the PPE) between two drawing steps: all words of the top level, calls with the kind of list"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1]; lo,hi=int(sys.argv[2]),int(sys.argv[3]); m=M(rec); best=None
for h in frame_start(m):
    n=sum(1 for x in walk(m,h))
    if best is None or n>best[0]: best=(n,h)
a=best[1]; base,slot,ng=m.h[14],m.h[15],len(NAMES); on=False; k=None; line=[]; ret=0; cnt=0
def flush():
    global line
    if line: print('   '+' '.join(line)); line=[]
while True:
    w=m.u(a)
    if w is None: print('missing %x'%a); break
    if w&0xe0000003==0x20000000:
        t=m.base+(w&0x1ffffffc)
        if on: flush(); print('%x JUMP %x'%(a,t))
        if t==a: break
        a=t; continue
    if w&3==1: a=m.base+(w&0xfffffffc); continue
    if w&3==2:
        t=m.base+(w&0x1ffffffc)
        if on: flush(); x=m.u(t); print('%x CALL %x  [%s]'%(a,t,' '.join('%08x'%(m.u(t+4*i) or 0) for i in range(6))))
        a+=4; continue
    if w==0x20000: print('RETURN at top'); break
    c=w>>18&0x7ff; me=w&0xfffc
    if not c: a+=4; continue
    V=[m.u(a+4+4*i) for i in range(c)]
    if me==0x1800:
        z=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=z<2*ng:
            if z>>1==lo and not z&1: on=True
            if on: flush(); print('%x --- step %d %s %s'%(a,z>>1,NAMES[z>>1],'end' if z&1 else 'begin'))
            if z>>1==hi and z&1: break
            a+=4+4*c; continue
    if on: line.append('%s%x(%s)'%('*' if w&0x40000000 else '',me,' '.join('%x'%v for v in V[:8])+(' ..%d'%c if c>8 else '')))
    if len(line)>=8: flush()
    a+=4+4*c
