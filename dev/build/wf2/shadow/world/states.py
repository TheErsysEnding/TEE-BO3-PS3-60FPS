"""states.py rec: which chip states do the draws of the two sun maps have (all registers of the draw except what belongs to the single thing)? For the big ones (64 indices and more) and all"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
SKIP={0x181c,0x1efc,0x1808,0x1824,0x1714,0x1710,0x1e9c}
for rec in sys.argv[1:]:
    m=M(rec); k=-1; S=[collections.Counter(),collections.Counter()]; T=[collections.Counter(),collections.Counter()]; X={}; base=[None,None]
    for o in draws(m,(8,)):
        if isinstance(o,tuple): continue
        if not o.prim: k+=1; continue
        if k>1: break
        n=sum(c for f,c in o.R); g=o.G; at0=g.get(0x1680)
        key=(o.vp,)+tuple(sorted((r,v) for r,v in g.items() if r not in SKIP and r!=0x1680 and not 0xb80<=r<0xc00))
        X.setdefault(key,g); S[k][key]+=1 if n>=64 else 0; T[k][key]+=1
    for k in (0,1):
        print(rec,'map',k,'states',len(T[k]))
        ref=max(S[k],key=lambda q:S[k][q]); rs=dict(ref[1:])
        for q,c in sorted(T[k].items(),key=lambda t:-t[1])[:40]:
            s=dict(q[1:]); print('  %5d draws %5d big  vp %x '%(c,S[k][q],q[0]),' '.join('%x:%x'%(r,s.get(r,0xdead)) for r in sorted(set(s)|set(rs)) if s.get(r)!=rs.get(r))[:230])
        print('  reference:',' '.join('%x:%x'%(r,v) for r,v in sorted(rs.items())))
