"""seqs.py rec: the command sequences between two draws of every list: how often each one occurs (empty words as eN, calls as C[..])"""
import sys, collections; sys.path[:0]=['@BO3@/build/wf2/mem']
from frame import *
rec=sys.argv[1]; top=int(sys.argv[2]) if len(sys.argv)>2 else 5; m=Mem(rec); POOL=0x384d6500; H=[]
num=m.u(POOL+12); fd=m.u(POOL+8)
for i in range(0x184000>>14):
    h=POOL+0x4000*i
    if m.u(h+8)==fd and m.u(h+12)==num and m.u(h+16)&3==2: H.append(h)
STEP=[8,8,9,9,9,9,11,14,12,17,16,15,18,19,20,'k',31,36,'k2']
for n,h in enumerate(H):
    a=h+0x80; ret=None; S=[]; P=collections.Counter(); e=0; draws=0
    def fl():
        global e
        if e: S.append('e%d'%e); e=0
    while True:
        w=m.u(a)
        if w&0xe0000003==0x20000000:
            t=m.base+(w&0x1ffffffc)
            if t==h+0x10: break
            a=t; continue
        if w&3==2: fl(); S.append('CALL'); a+=4; continue
        k=w>>18&0x7ff
        if not k: e+=1; a+=4; continue
        fl(); me=w&0xfffc; v=m.u(a+4); s='%x'%me
        if me==0x1efc: s='c%d'%((k-1)//4)
        elif me==0xb80: s='p%d'%(k//4)
        elif me==0x1e98: s='off' if v==0x01000000 else 'IF'
        elif k>1: s+='*%d'%k
        a+=4+4*k
        if me==0x1714:                                   # draw: 1714 181c*2 1808 1824*k 1808
            for _ in range(4): a+=4+4*(m.u(a)>>18&0x7ff)
            P[' '.join(S)]+=1; S=[]; draws+=1; continue
        S.append(s)
    print('list %d step %s: %d draws, %d different ways, the most frequent:'%(n,STEP[n],draws,len(P)))
    for q,c in P.most_common(top): print('   %5d x %s'%(c,q[:230]))
