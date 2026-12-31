"""stages.py snap prev: runs the drawing job of version 19 for every list of the picture: what does each list draw (matrix, eye, state, number of figure draws)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); ARG=sys.argv[1:]
from litjob import *
name,which=ARG[0],ARG[1]; m=snap.S(name); cur=m.u(0xe0be58); fd=cur if which=='cur' else {0x1a8ac80:0x1997400,0x1997400:0x1a8ac80}[cur]; view=m.u(fd+0xda2cc); rows=['%08x'%m.u(view+0x80+4*i) for i in range(16)]; print('view rows',rows)
for stage in range(0,20):
    L=m.u(view+1904)+48*stage; n=m.u(L+4)
    if not n or n>5000: continue
    try: X,mem,base,k=runlit(m,name,'lit19',fd,stage,dump=0x40000)
    except AssertionError as e: print(stage,n,'does not run here',str(e)[-160:].replace('\n',' ')); continue
    rd=lambda a: int(mem[(a-base)//4]) if base<=a<base+4*len(mem) else None; S=follow(rd,base,base,base+4*len(mem)); C={}; c=0; st={}; ns=0; vp=set(); figs=0
    for a,x,v in S:
        if not isinstance(x,int) or not x: continue
        me=x&0x1ffc
        if me==0x1efc:
            for q in range(0,len(v)-1): C[4*v[0]+q]=v[1+q]
            if v[0]<=372<v[0]+(len(v)-1)//4+1: vp.add(tuple('%08x'%C.get(1488+q,0) for q in range(16)))
        elif x>>30==0:
            for q,w in enumerate(v): st[me+4*q]=w
        if me==0x1808 and v==(5,): ns+=1; figs+=st.get(0x40908 and 0x908,0)==0x505
    calls=sum(1 for a,x,v in S if x=='call'); print('stage %d: list %d, %d commands, %d draws, %d calls, matrices %d, memory %x'%(stage,n,len(S),ns,calls,len(vp),k),[' '.join(p) for p in list(vp)[:2]])
