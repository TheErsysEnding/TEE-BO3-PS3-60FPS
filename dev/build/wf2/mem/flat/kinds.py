"""kinds.py rec: what commands the lists consist of, by class of the SPE program (tab) and by pattern: which command follows which"""
import sys, collections; sys.path[:0]=['@BO3@/build/wf2/mem','@BO3@/build/wf2/mem/flat/spe']
from frame import *; import frame, mktab
rec=sys.argv[1]; m=Mem(rec); POOL=0x384d6500; H=[]
num=m.u(POOL+12); fd=m.u(POOL+8)
for i in range(0x184000>>14):
    h=POOL+0x4000*i
    if m.u(h+8)==fd and m.u(h+12)==num and m.u(h+16)&3==2: H.append(h)
C=collections.Counter(); W=collections.Counter(); N=collections.Counter(); pat=collections.Counter()
for n,h in enumerate(H):
    a=h+0x80; ret=None; prev='start'
    while True:
        w=m.u(a)
        if w&0xe0000003==0x20000000:
            t=m.base+(w&0x1ffffffc)
            if t==h+0x10: break
            C['jump']+=1; a=t; continue
        if w&3==2: C['call']+=1; ret=a+4; a=m.base+(w&0x1ffffffc); prev='call'; continue
        if w==0x20000: C['ret']+=1; a=ret; prev='ret'; continue
        k=w>>18&0x7ff
        if not k: C['empty']+=1; W['empty']+=1; a+=4; continue
        me=w&0xfffc; t=mktab.T[me>>2] if me<0x2000 else -1
        key={-1:'other unit',0:'out',1:'1efc n=%d'%(min((k-1)//4,99)),2:'1e9c',3:'b80 k=%d'%k,4:'state %x'%me,5:'1e98'}.get(t,'plain k=%d'%min(k,9)); key2='%x'%me
        C[key]+=1; W[key]+=k+1; N[key2]+=1; pat[(prev,key2)]+=1; prev=key2; a+=4+4*k
print(rec,len(H),'lists'); print('class: commands words'); [print('  %-14s %6d %7d'%(k,v,W[k])) for k,v in C.most_common(30)]
print('methods',' '.join('%s:%d'%x for x in N.most_common(45)))
print('pairs',' '.join('%s>%s:%d'%(a,b,v) for (a,b),v in pat.most_common(50)))
