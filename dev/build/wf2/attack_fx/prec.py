"""prec.py: do the game's own programs use 16 bit precision with a full register as target?"""
from lib import *; from dump import assets; from fxlib import load; from asm import swp
S=snap(); C=collections.Counter(); ex={}; n=0
for x in assets(S):
    if x['vram'] or not x['data']: continue
    try: t=load(S,x)
    except Exception: C['not read']+=1; continue
    p=t.prog; o=0; n+=1
    while o+16<=len(p):
        w=[swp(q) for q in struct.unpack_from('>4I',p,o)]; o0=o; o+=16
        if any(q&3==2 for q in w[1:]): o+=16
        op=w[0]>>24&63; half=w[0]>>7&1; pr=w[0]>>22&3; none=w[0]>>30&1
        if not none: C['dest %s precision %d'%('H' if half else 'R',pr)]+=1
        if not none and not half and pr: ex.setdefault(pr,[]).append((x['name'],o0//16,op))
        if w[0]&1: break
print(n,'programs',dict(C)); 
for k,v in ex.items(): print('precision',k,'with R target:',len(v),v[:5],collections.Counter(q[2] for q in v).most_common(8))
