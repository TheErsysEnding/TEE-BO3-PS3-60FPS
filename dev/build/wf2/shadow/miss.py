import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M('frame1'); C=collections.Counter(); lo=1<<40; hi=0; S=collections.Counter(); N=collections.Counter()
for o in draws(m,tuple(range(48))):
    if isinstance(o,tuple) or not o.prim: continue
    b=[]
    for k in range(16):
        f=o.G.get(0x1740+4*k,2)
        if f>>4&15 and o.G.get(0x1ff0,0xffff)>>k&1:
            v=o.G.get(0x1680+4*k,0)
            if v>>31: b.append(v&0x7fffffff)
    if o.idx and o.G[0x1820]&1: b.append(o.G[0x181c])
    N[o.step]+=1
    if any(x>=0x9300000 for x in b): S[o.step]+=1; lo=min([lo]+[x for x in b if x>=0x9300000]); hi=max([hi]+b)
print('draws with data in main memory behind 39300000, per step:',{NAMES[k]:(v,N[k]) for k,v in S.items()}); print('from %x to %x'%(0x30000000+lo,0x30000000+hi))
import hashlib
# is the snapshot r20 the same as frame1 where both exist (static data)?
a=M('hf0','r20'); 
for x in (0x3416b720,0x348a6c00,0x3752aa70,0x38100000,0x36000000,0x39200000,0x35000000,0x37000000,0x38f00000):
    p=m.arr(x,65536,'u1'); q=[r for r in a.R if r[0]==0x30000000 and r[1]>0x9000000][0]; q=np.frombuffer(q[2],'u1',65536,q[3]+x-0x30000000); print('%x same bytes %.3f'%(x,(p==q).mean()))
