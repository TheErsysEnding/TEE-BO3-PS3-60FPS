"""bones.py rec: matrices of the bones in the command stream (calls with constants only): per step number of calls, words, how often the same palette comes again, how often it is still in the chip (nothing else has written these constants since)"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1; u=m.u
def block(t):
    a=t; R=[]; other=False; n=0
    while True:
        w=u(a)
        if w==0x20000: return R,other,n+1
        k=w>>18&0x7ff; me=w&0x1fffc
        if me==0x1efc: R.append((u(a+4),(k-1)//4,a+8))
        elif me!=0x100 and k: other=True
        n+=1+k; a+=4+4*k
B={}; own={}      # constant register -> (block, place) that wrote it last
C=collections.defaultdict(collections.Counter); D=collections.defaultdict(set); ex=[]
inblk=None
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    r=me&0x1ffff
    if me==0x20001:
        t=V[0]
        if t not in B: B[t]=block(t)
        R,o,n=B[t]
        if R and not o:
            c=C[st]; c['calls']+=1; c['words']+=n; D[st].add(t); c['again']+= t in D[st] and 0
            regs=[(x+i,s+16*i) for x,k,s in R for i in range(k)]
            same=sum(own.get(x)==s for x,s in regs); c['regs']+=len(regs); c['regs still there']+=same; c['whole palette still there']+= same==len(regs)
            sm=sum(m.b(own[x],16)==m.b(s,16) for x,s in regs if x in own and own[x] is not None); c['regs with the same value']+=sm
        for x,k,s in R:
            for i in range(k): own[x+i]=s+16*i
        continue
    if r==0x1efc and len(V)>1 and not any(b<=a<b+4*B[b][2] for b in ()):
        x=V[0]
        for i in range((len(V)-1)//4): own[x+i]=a+8+16*i
    if r==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96 and q%2==0: st=q//2
for s in sorted(C): print(rec,'step',s,dict(C[s]),'different palettes',len(D[s]))
