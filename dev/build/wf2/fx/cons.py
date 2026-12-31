"""cons.py [name part] [steps]: numbers the game fills into the effect templates per draw (recordings hf0 = calm, hf1 = fire)"""
import sys, json, collections, struct; A=sys.argv[1:]; sys.argv=['x','hf0']; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fpload']
from fpstat import *; from fpopt import parse
from dump import *
part=A[0] if A else 'effect_simple'; steps=[int(x) for x in A[1].split(',')] if len(A)>1 else [36]
S=Snap('r20c'); T={x['name']:load(S,x) for x in assets(S) if part in x['name']}; MJ=json.load(open('@BO3@/build/wf2/fpload/match.json'))
sw=lambda w:((w>>16)|(w<<16))&0xffffffff
for rec in ('hf0','hf1'):
    m=Mem(rec); by={(s,a):h for s,a,c,nd,nv,h in MJ[rec]}; V=collections.OrderedDict()
    for s,a,ct,nd,nv,b in fps(m,steps):
        h=by.get((s,a))
        if not h or h[0] not in T or T[h[0]] is None: continue
        t=T[h[0]]; r=[]
        for c,d,P in t.con: r.append((c,tuple('%g'%struct.unpack('>f',struct.pack('>I',sw(x)))[0] for x in struct.unpack_from('>4I',b,16*P[0]))))
        k=(h[0],tuple(r)); v=V.setdefault(k,[0,0]); v[0]+=nd; v[1]+=nv
    print('==',rec)
    for (n,r),v in sorted(V.items()): print(n.split('#')[1],'draws %3d idx %6d'%tuple(v),' '.join('c%d(%s)'%(c,','.join(x)) for c,x in r))
