"""words.py rec: command words per step (as the chip reads them, calls followed), draws, words per draw; constants, program and texture words apart"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); import sm
rec=sys.argv[1]; m=sm.M(rec); best=None
for h in sm.frame_start(m):
    n=sum(1 for x in sm.walk(m,h))
    if best is None or n>best[0]: best=(n,h)
base,slot,ng=m.h[14],m.h[15],len(sm.NAMES); st=[]; T=collections.defaultdict(collections.Counter)
def cls(x):
    if x==0x1efc: return 'const'
    if 0x1f00<=x<0x1f80: return 'const'
    if 0xb80<=x<0xc00 or x in (0x1e9c,0x1ea0): return 'vprog'
    if 0x1a00<=x<0x1c00 or 0x1840<=x<0x1880: return 'tex'
    if x in (0x8e4,0x1d60,0x1fd8): return 'fprog'
    if 0x1680<=x<0x1780 or 0x1740<=x<0x1780: return 'array'
    if x in (0x1808,0x1824,0x1814,0x181c,0x1820,0x1714,0x1710): return 'draw'
    if x in (0x1e98,0x17c8,0x1800): return 'cond'
    return 'other'
for a,me,V in sm.walk(m,best[1]):
    if isinstance(me,str): break
    s=st[-1] if st else -1
    if me==0x20001: T[s]['calls']+=1; continue
    ni=me>>16; x=me&0xffff
    if x==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1:
                if st and st[-1]==k>>1: st.pop()
                if k in (1,3): break
            else: st.append(k>>1)
            continue
    c=cls(x); T[s]['words']+=len(V)+1; T[s]['commands']+=1; T[s][c]+=len(V)+1; T[s]['n_'+c]+=1
    if x==0x1808 and V[0]: T[s]['draws']+=1
    if x==0x1efc: T[s]['vectors']+=(len(V)-1)//4
for s in sorted(T):
    t=T[s]; d=t['draws'] or 1
    if t['words']>1000: print('%3d words %7d (%5.1f per draw) commands %6d calls %5d draws %5d | '%(s,t['words'],t['words']/d,t['commands'],t['calls'],t['draws'])+' '.join('%s %d/%d'%(c,t[c],t['n_'+c]) for c in ('const','vprog','fprog','tex','array','draw','cond','other')))
tot=collections.Counter(); [tot.update(t) for t in T.values()]; print('all',dict(tot))
