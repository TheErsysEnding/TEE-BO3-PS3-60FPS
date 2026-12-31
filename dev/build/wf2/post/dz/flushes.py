"""flushes.py: all commands about caches, waits and depth between the last draw that writes depth and the effects step, one recorded picture"""
import sys; REC=sys.argv[1:] or ['frame2']; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
from pm import *
INT={0x1fd8:'texture memory forgotten (1fd8)',0x110:'wait until idle (110)',0x100:'100',0x1fec:'1fec',0x1ffc:'1ffc',0x1d78:'1d78',0x1ea4:'1ea4',0x1ea8:'1ea8',0x1eac:'1eac',0x1eb8:'1eb8',0x1e94:'1e94',0x17c8:'17c8',0x17cc:'17cc',0x1d8c:'1d8c',0x1d94:'clear 1d94',0x214:'depth place',0x198:'depth memory',0x210:'colour place',0x6c:'6c',0x68:'68',0x64:'64',0x1d6c:'1d6c',0x1d70:'1d70',0x1d74:'1d74',0xa70:'depth write',0x1d88:'1d88',0x1d8c:'1d8c',0xa74:'depth test'}
import collections
for rec in REC:
    m=M(rec,None); base,slot=m.h[14],m.h[15]; s0=base+slot*2*len(NAMES); st=[]; nd=0; out=[]; R={}; last=0
    for a,k,v in walk(m,best(m)):
        if isinstance(k,str) or k==0x20001: continue
        meth=k&0xffff; inc=not k&0x10000
        for i,x in enumerate(v):
            q=meth+4*i if inc else meth
            if q==0x1800:
                t=(x>>4&0xfffff)-s0
                if 0<=t<2*len(NAMES):
                    if t&1: st and st.pop()
                    else: st.append(t>>1)
                    out.append(('STEP %d %s'%(t>>1,'end' if t&1 else NAMES[t>>1]),a,nd))
                continue
            R[q]=x
            if q==0x1808 and x: nd+=1; (R.get(0xa70) and R.get(0x214)==0x1260000) and out.append(('draw with depth write',a,nd)); (st and st[-1]==23) and out.append(('DRAW',a,nd))
            if q in INT: out.append((INT[q]+' = %x'%x,a,nd))
    # shorten: from the last draw with depth write before step 23 to the start of step 36 + 3 lines
    i36=next(i for i,o in enumerate(out) if o[0].startswith('STEP 36 ') and 'end' not in o[0]); i0=max(i for i in range(i36) if out[i][0]=='draw with depth write'); print('=====',rec)
    for o in out[i0:i36+14]: print('%-44s at %x draws %d'%o)
