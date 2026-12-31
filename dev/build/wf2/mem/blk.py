"""blk.py rec: the called blocks with a vertex program: per step how many calls, how many different blocks, how many words, and how often the last block of the same list is called again"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; u=m.u; a=H[0]; n=0; st=-1
def info(q):
    n=0; vp=0; con=0; oth=0
    while True:
        w=u(q)
        if w==0x20000 or w is None: return n,vp,con,oth
        k=w>>18&0x7ff; me=w&0xfffc
        if 0xb80<=me<0xc00: vp+=k
        elif me==0x1efc: con+=k+1
        else: oth+=1+k
        n+=1+k; q+=4+4*k
S=collections.defaultdict(list)
while n<4000000:
    n+=1; w=u(a)
    if w is None: break
    if w&0xe0000003==0x20000000 or w&3==1:
        t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc)
        if t==a: break
        a=t; continue
    if w&3==2:
        t=m.base+(w&0x1ffffffc); i=info(t)
        if i[1] and i[0]>60: S[st].append((t,a,i))
        a+=4; continue
    if w==0x20000: a+=4; continue
    k=w>>18&0x7ff; me=w&0xfffc
    if me==0x1800:
        q=((u(a+4)&0xffffff)>>4)-base-slot*96
        if 0<=q<96 and q%2==0: st=q//2
    a+=4+4*k
tot=collections.Counter()
print('step calls blocks  words(sum)  words(mean) vp  constants  other  align16 of block  align of caller   same as one of the last 1 2 4 8 16 32')
for s in sorted(S):
    L=S[s]; d=len({t for t,_,_ in L}); W=sum(i[0]+1 for _,_,i in L)
    same=[]
    for K in (1,2,4,8,16,32): same.append(sum(L[j][0] in {x[0] for x in L[max(0,j-K):j]} for j in range(len(L))))
    print('%4d %5d %5d %8d %8.0f %6.0f %6.0f %6.0f   %s %s   %s'%(s,len(L),d,W,W/len(L),sum(i[1] for _,_,i in L)/len(L),sum(i[2] for _,_,i in L)/len(L),sum(i[3] for _,_,i in L)/len(L),dict(collections.Counter(t&15 for t,_,_ in L)),dict(collections.Counter(a&15 for _,a,_ in L)),same))
    tot['c']+=len(L); tot['w']+=W
allb={t for L in S.values() for t,_,_ in L}; print('sum',dict(tot),'different blocks',len(allb),'largest words',max(i[0] for L in S.values() for _,_,i in L))
