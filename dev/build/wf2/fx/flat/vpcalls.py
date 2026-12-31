"""vpcalls.py frame2: does the drawing job load a vertex program again when only the technique (another material) changes?  Counts calls of the lists with vertex programs per step."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,collections; REC=sys.argv[1]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/mem']
from frame import *
m=Mem(REC); H=starts(m); best=None
for s in H:
    n=sum(1 for _ in walk(m,s,200000))
    if best is None or n>best[0]: best=(n,s)
base,slot,ng=m.h[14],m.h[15],len(NAMES); st=[]; T=collections.defaultdict(collections.Counter); vp=None; fp=None; lastfp=None; calls=[]; ex=collections.Counter(); hist=collections.defaultdict(list)
for a,me,V in walk(m,best[1]):
    if isinstance(me,str): break
    if me>=0x20000:
        calls.append(V[0]); continue
    non=me>>16; me&=0xffff
    if me==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1:
                if st and st[-1]==k>>1: st.pop()
                if k in (1,3): break
            else: st.append(k>>1)
            continue
    if me==0x8e4: fp=V[0]
    if me<=0x1808<me+4*len(V) and not non and V[(0x1808-me)>>2]:
        s=st[-1] if st else 99; t=T[s]; t['draws']+=1; t['fp changes']+=fp!=lastfp; lastfp=fp
        for c in calls:
            w=m.u(c); hist[s].append((c,w))
            t['calls']+=1
            if c==vp: t['same list again']+=1
            vp=c
        calls=[]
for s in (14,15,16,17,18,19,31,36): print(s,NAMES[s],dict(T[s]),len({c for c,_ in hist[s]}),'different lists; first words',collections.Counter('%x'%(w or 0) for _,w in hist[s]).most_common(4))
