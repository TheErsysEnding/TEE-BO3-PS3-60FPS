"""join.py rec steps: neighbouring draws with the same state: how many continue the index range of the one before (a), how many only have another index address (b)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1]); st=tuple(int(x) for x in sys.argv[2].split(',')); start=None
SK={0x1714,0x1710,0x181c,0x1820,0x1808,0x1718}
# state signature between draws: walk the stream and note every method written between two draws
def scan(step):
    best=None
    for h in frame_start(m):
        n=sum(1 for x in walk(m,h))
        if best is None or n>best[0]: best=(n,h)
    base,slot,ng=m.h[14],m.h[15],len(NAMES); S=[]; O=[]; ch=set(); G={}; cur=None; words=0
    for a,me,V in walk(m,best[1]):
        if isinstance(me,str): break
        if me==0x20001: ch.add(('CALL',V[0])) if G.get('call')!=V[0] else 0; G['call']=V[0]; continue
        ni=me>>16; me&=0xffff
        if me==0x1800:
            k=(V[0]>>4&0xfffff)-base-slot*2*ng
            if 0<=k<2*ng:
                if k&1:
                    if S and S[-1]==k>>1: S.pop()
                    if k in(1,3): break
                else: S.append(k>>1); ch.add('step')
                continue
        if S and S[-1]==step: words+=len(V)+1
        if me==0x1efc:
            p=V[0]
            for i,v in enumerate(V[1:]):
                if G.get(('c',4*p+i))!=v: ch.add('const'); G[('c',4*p+i)]=v
            continue
        for i,v in enumerate(V):
            x=me if ni else me+4*i
            if x==0x1808:
                if v: cur=[]
                elif cur is not None:
                    if S and S[-1]==step: O.append((G.get(0x181c),G.get(0x1820),cur,ch))
                    ch=set(); cur=None
            elif x==0x1824: cur.append((v&0xffffff,(v>>24)+1))
            elif x==0x1814: cur.append((v&0xffffff,(v>>24)+1)); ch.add('array')
            elif x in SK: G[x]=v
            elif x in(0x17c8,0x1800,0x1e98): ch.add('%x'%x)
            elif 0x1f00<=x<0x1f80 or 0xb80<=x<0xc00: ch.add('up')
            else:
                if G.get(x)!=v: ch.add(x); G[x]=v
    return O,words
for s in st:
    O,w=scan(s); a=b=0; tri=0; C=collections.Counter(); runs=0; back=0; span=0; pr=None; pb=None
    for p,q in zip(O,O[1:]):
        if not q[3] and p[1]==q[1]:
            e=p[0]+2*(p[2][-1][0]+p[2][-1][1]); 
            if q[0]==e: a+=1
            else: b+=1; back+=q[0]<p[0]
        for x in q[3]: C[x if isinstance(x,str) else 'reg' if isinstance(x,int) else x[0]]+=1
    n=sum(c for o in O for f,c in o[2]); print('step %d %s: draws %d, indices %d, words %d | joinable: continuing %d, other place %d (backwards %d) -> %d draws left | changes %s'%(s,NAMES[s],len(O),n,w,a,b,back,len(O)-a-b,C.most_common(8)))
if len(sys.argv)>3:
    for s in st:
        O,w=scan(s); k=0
        for p,q in zip(O,O[1:]):
            if not q[3] and p[1]==q[1] and q[0]==p[0]+2*(p[2][-1][0]+p[2][-1][1]):
                k+=1
                if k<=int(sys.argv[3]): print('  %x+%d -> %x+%d'%(p[0],sum(c for f,c in p[2]),q[0],sum(c for f,c in q[2])),p[2][:3],q[2][:3])
