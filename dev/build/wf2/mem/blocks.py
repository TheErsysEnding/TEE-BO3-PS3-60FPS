"""blocks.py rec step..: the called blocks of a step in order (address, words, short hash of the whole block, of the program, pixel program), and which blocks have the same contents"""
import sys, collections, hashlib; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; want=[int(x) for x in sys.argv[2:]]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; u=m.u
def block(t):
    a=t; W=[]
    while True:
        w=u(a); W.append(w)
        if w==0x20000: break
        k=w>>18&0x7ff; W+=[u(a+4+4*i) for i in range(k)]; a+=4+4*k
    return W
B={}; seq=collections.defaultdict(list); nd=0
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    if me==0x20001:
        t=V[0]
        if t not in B: B[t]=block(t)
        seq[st].append((nd,t)); continue
    if me==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96 and q%2==0: st=q//2; nd=0
    if me==0x1808 and V[0]==0: nd+=1
h=lambda W: hashlib.md5(struct.pack('>%dI'%len(W),*W)).hexdigest()[:6]
for s in want:
    print('step',s,' '.join('%d:%x(%d,%s)'%(n,t,len(B[t]),h(B[t])) for n,t in seq[s])[:1500])
    D=collections.defaultdict(set)
    for n,t in seq[s]: D[h(B[t])].add(t)
    print('   blocks %d, different contents %d'%(len(set(t for n,t in seq[s])),len(D)))
if len(want)==1:
    L=sorted(set(t for n,t in seq[want[0]]))[:6]
    for t in L: print('%x:'%t,' '.join('%x'%x for x in B[t][:48]))
