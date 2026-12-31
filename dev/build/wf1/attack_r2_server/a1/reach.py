"""static: from which places of the main thread's way between the start of the portalled jobs (16f234) and the wait (41e8cc) can the collection 281d50 be reached by direct calls?"""
import struct, bisect, collections
E=open('@BO3@/build/patch/zm_t36s.elf','rb').read(); h=struct.unpack_from('>Q',E,32)[0]
S=[struct.unpack_from('>2I6Q',E,h+56*i) for i in range(struct.unpack_from('>H',E,56)[0])]
t=[s for s in S if s[0]==1 and s[3]==0x10000][0]; base=t[3]; code=E[t[2]:t[2]+t[5]]; W=struct.unpack('>%dI'%(len(code)//4),code[:len(code)//4*4])
starts=[base+4*i for i,w in enumerate(W) if w>>16==0xf821 and w&3==1]
def fn(a): i=bisect.bisect_right(starts,a)-1; return starts[i] if i>=0 else base
def tgt(i):
    w=W[i]
    if w>>26!=18: return None
    d=w&0x3fffffc; d-=0x4000000 if d&0x2000000 else 0; return base+4*i+d
calls=collections.defaultdict(set); back=collections.defaultdict(set)
for i,w in enumerate(W):
    x=tgt(i)
    if x is None or not base<=x<base+len(code): continue
    f=fn(base+4*i)
    if w&1 or fn(x)!=f: calls[f].add(x); back[fn(x) if x not in starts else x].add((base+4*i,f))
def leaf(x): return x if x in calls else fn(x) if fn(x)==x else x
def reach(x,goal):
    seen={x:None}; q=collections.deque([x])
    while q:
        a=q.popleft()
        if a==goal:
            p=[]; 
            while a is not None: p.append('%x'%a); a=seen[a]
            return p[::-1]
        for b in calls.get(a,()):
            if b not in seen: seen[b]=a; q.append(b)
print('callers of the collection:', sorted('%x'%f for a,f in back[0x281d50]))
for lo,hi,name in ((0x16f238,0x16f6b0,'rest of 16dee0'),(0x41d668,0x41e8cc,'41d668 up to the wait')):
    for i in range((lo-base)//4,(hi-base)//4):
        x=tgt(i)
        if x is None or not W[i]&1: continue
        p=reach(x,0x281d50)
        if p: print('%-22s %x calls %x: way %s'%(name,base+4*i,x,' > '.join(p)))
