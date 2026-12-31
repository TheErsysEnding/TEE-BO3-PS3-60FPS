"""fence_same.py r20|fire from to final|live : near the end of a piece the game itself sometimes writes a jump to itself (waits for the commands behind it) and one more command.
Every stream of the part (its own commands taken out) must be one of the streams that the game writes itself at some position."""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); ARG=sys.argv[1:]; RNG=[int(a) for a in ARG if a.isdigit()]; sn=[a for a in ARG if a in('r20','fire')][0]; form=[a for a in ARG if a in('final','live')][0]; sys.argv=sys.argv[:1]
from t_fence import *
t=F(sn); t.stamps=0; g=lambda S:[x for x in nn(S) if not (x[0]==0x1800 and (x[1]&0xffffff)>>4<16)]; G={}; bad=[]; cnt={}
for w in range(RNG[0]-110,RNG[1]): a,r=t.go(None,w); t.chip(a); k=tuple(g(t.S)); G.setdefault(k,len(G))
for w in range(*RNG):
    a,r=t.go(form,w); t.chip(a); k=tuple(strip(g(t.S))[0]); cnt[G.get(k,-1)]=cnt.get(G.get(k,-1),0)+1
    if k not in G: bad.append(w)
print(sn,form,'positions',RNG,'different streams of the game itself:',len(G),'; runs of the part per stream:',cnt,'; not among them:',bad[:10])
