"""asked.py rec..: every condition with a number from 8192 on: was this number reported earlier in the same picture? distance in command words; how many conditions per step, what the counter memory of the recording holds"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
for rec in sys.argv[1:]:
    m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=[]; ng=len(NAMES); rep={}; n=0; miss=collections.Counter(); ok=collections.Counter(); dist=[]; dbl=0; order=[]
    for a,me,V in walk(m,H[0]):
        if isinstance(me,str): print('end',hex(a),me); break
        if me>=0x20000: continue
        non=me>>16; me&=0xffff; n+=1+len(V)
        if me==0x1800:
            q=V[0]>>4&0xfffff; k=q-base-slot*2*ng
            if 0<=k<2*ng:
                if k&1:
                    if st and st[-1]==k>>1: st.pop()
                    if k in(1,3): break
                else: st.append(k>>1)
                continue
            if q>=8192:
                if q in rep: dbl+=1
                rep[q]=n; order.append((n,q,st[-1]))
        if me==0x1e98 and V[0]>>24==2:
            q=V[0]>>4&0xfffff
            if q in rep: ok[st[-1]]+=1; dist.append(n-rep[q])
            else: miss[st[-1]]+=1
    print(rec,'reports',len(rep),'range',min(rep),max(rep),'reported twice',dbl,'asked and reported before',dict(ok),'asked without a report in this picture',dict(miss),'smallest distance in words',min(dist) if dist else None)
