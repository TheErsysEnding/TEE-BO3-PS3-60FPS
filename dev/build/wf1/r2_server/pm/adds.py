"""adds.py snap: number of jobs added since the start of the game per definition (definition +8, raised by the PPE) against the number of jobs taken out per queue (number of the first pointer)"""
import sys, struct; sys.path[:0]=['@BO3@/build/wf1/r2_server']; import sv, pickle, collections
sn=sys.argv[1]; m=sv.mk(sn,who='main'); r=m.r32; T=[]
# list of all types: chain +32; start: any known type, go through all by scanning for the chain
def s(a):
    try: b=m.read(a,48); return b[:b.index(0)].decode('latin1')
    except Exception: return '?'
B={}; 
for a,n in ((0xdd0000,0x2cc0000-0xdd0000),):
    b=m.read(a,n); B[a]=b
W=struct.unpack('>%dI'%(len(B[0xdd0000])//4),B[0xdd0000]); base=0xdd0000; g=lambda a:W[(a-base)>>2] if base<=a<base+4*len(W) else r(a)
known=[0x1cc5890,0xf1c4e0,0x212b678,0x1c1678 and 0x1c41678]; types=set()
# a type: +0 name pointer to text, +4 kind<8, +8 function or 0, +12 program or 0
for t in known:
    x=t
    while x and x not in types and base<=x<base+4*len(W): types.add(x); x=g(x+32)
P={}
for i,w in enumerate(W):
    P.setdefault(w,[]).append(i) if w in types else None
# predecessors in the chain
ch=True
while ch:
    ch=False
    for i,w in enumerate(W):
        if w in types:
            t=base+4*i-32
            if t not in types and t>base and g(t) and s(g(t)).isprintable() and len(s(g(t)))>3 and g(t+4)<16 and g(t+12)<0x3000000: types.add(t); ch=True
print(sn,len(types),'types'); D=[]
for i,w in enumerate(W):
    if w in types:
        d=base+4*i; n=g(d+4); c=g(d+8); q=g(d+20)
        if 0<n<=4096 and n%4==0 and c<1<<30 and (q==0 or 0xe46750<=q<0xe46900 or q in (0x212b6a0,0x38f79e50)): D.append((c,d,n,q,w))
S=collections.Counter()
for c,d,n,q,t in sorted(D,reverse=True):
    qq=q or (0xe467d0 if not g(t+12) else 0xe46750 if g(t+8) else 0xe46810); S[qq]+=c
    if c: print('  %9d  def %x args %d queue %s %x  %s'%(c,d,n,'given' if q else 'type ',qq,s(g(t))))
print('added / taken out:'); [print('  %x  %d  %d'%(q,S[q],r(q+28))) for q in (0xe46750,0xe46790,0xe467d0,0xe46810,0xe46850,0xe46890,0x212b6a0,0x38f79e50)]
