"""segs.py rec step..: the pieces of the command stream of a step: address ranges, words, draws, reports, conditions"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; want=[int(x) for x in sys.argv[2:]]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=0; nxt=None; S=[]; cur=None
for a,me,V in walk(m,H[0]):
    if isinstance(me,str): break
    k=me&0x1ffff
    if cur is None or not (nxt is not None and 0<=a-nxt<=64):
        cur=[st,a,a,0,0,0,0,'']; S.append(cur)
    nxt=a+4+4*len(V); cur[2]=nxt; cur[3]+=1+len(V)
    if k==0x1800:
        q=((V[0]&0xffffff)>>4)-base-slot*96
        if 0<=q<96:
            if q%2==0: st=q//2; cur=[st,nxt,nxt,0,0,0,0,'B']; S.append(cur)
            else: cur[7]+='E'; cur=[-1,nxt,nxt,0,0,0,0,'']; S.append(cur)
            continue
        cur[5]+=1
    elif k==0x1808 and V[0]==0: cur[4]+=1
    elif k==0x1e98 and V[0]>>24==2: cur[6]+=1
for s in want:
    print('== step',s)
    for i,x in enumerate(S):
        if x[0]==s or (i and S[i-1][0]==s and x[0]==-1): print('  %x..%x %5d words %4d draws %4d reports %4d conditions %s'%(x[1],x[2],x[3],x[4],x[5],x[6],x[7]))
