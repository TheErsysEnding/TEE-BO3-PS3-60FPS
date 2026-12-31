"""step8cmd.py rec: everything in step 8 that is not a draw or its state: list of the other commands with their place"""
import sys; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/mem','@BO3@/src']
import cmdcheck as K, collections, json
rec=sys.argv[1]; want=int(sys.argv[2]) if len(sys.argv)>2 else 8
from sm import M, frame_start, walk, NAMES
m=M(rec); best=None
for h in frame_start(m):
    n=sum(1 for x in walk(m,h))
    if best is None or n>best[0]: best=(n,h)
base,slot,ng=m.h[14],m.h[15],len(NAMES); st=[]; inside=False; nd=0; cnt=collections.Counter(); O=[]; last=None; words=0
DR={0x1808,0x1824,0x1efc,0x181c,0x1820,0x1814}
for a,me,V in walk(m,best[1]):
    if isinstance(me,str): break
    if me==0x20001 or me>=0x20000: 
        if inside: cnt['call']+=1
        continue
    x=me&0xffff
    if x==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1: st.pop() if st else 0
            else: st.append(k>>1)
            ins=bool(st) and st[-1]==want
            if ins!=inside: O.append(('--- step %d %s'%(want,'begin' if ins else 'end'),nd)); inside=ins
            continue
    if not inside: continue
    words+=1+len(V)
    if x==0x1808 and V[0]: nd+=1
    cnt['%x'%x]+=1
    if x in DR or 0x1680<=x<0x1780 or x in (0x1710,0x1714,0x1830,0x1834,0x183c,0xa78,0xa7c,0x1828): continue
    O.append(('%x %s'%(me,' '.join('%x'%v for v in V[:10])),nd))
print(rec,'step',want,'draws',nd,'command words',words); prev=None
for t,n in O[int(sys.argv[3]) if len(sys.argv)>3 else 0:][:200]: print('%5d %s'%(n,t[:150]))
print(len(O)); print(cnt.most_common(40))
