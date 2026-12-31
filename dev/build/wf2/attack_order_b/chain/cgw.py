"""cgw.py off [off..]: who writes / reads cg + offset (constant offsets built with lis/ori + addc or used as index), whole program, simple walk through each function"""
import sys; ARG=[int(x,16) for x in sys.argv[1:]]; sys.path.insert(0,'@BO3@/src')
from strref import *
import bisect
W=e.W;B=e.B; s16=lambda v:((v&0xffff)^0x8000)-0x8000
LO,HI=min(ARG),max(ARG)+4
def scan():
    K={}; P={}; fn=0; O=[]
    st=set(e.starts)
    for i,w in enumerate(W):
        a=B+4*i
        if a in st: K={}; P={}; fn=a
        op=w>>26; rd=w>>21&31; ra=w>>16&31; rb=w>>11&31; x=w>>1&1023
        if op==15 and ra==0: K[rd]=(w&0xffff)<<16; P.pop(rd,0); continue
        if op==24:
            if rd in K and (w&0xffff or 1): K[ra]=K[rd]|(w&0xffff); P.pop(ra,0)
            elif rd in P and not w&0xffff: P[ra]=P[rd]; K.pop(ra,0)
            else: K.pop(ra,0); P.pop(ra,0)
            continue
        if op==14 and ra==0: K[rd]=s16(w); P.pop(rd,0); continue
        if op in(12,14):
            if ra in P: P[rd]=P[ra]+s16(w); K.pop(rd,0)
            elif ra in K: K[rd]=K[ra]+s16(w); P.pop(rd,0)
            else: K.pop(rd,0); P.pop(rd,0)
            continue
        if op==31 and x in(266,10):       # add, addc
            if ra in K and rb not in K: P[rd]=K[ra]+P.get(rb,0); K.pop(rd,0)
            elif rb in K and ra not in K: P[rd]=K[rb]+P.get(ra,0); K.pop(rd,0)
            else: K.pop(rd,0); P.pop(rd,0)
            continue
        if op==30 and (w>>2&7)in(0,1):    # clrldi/rldicl copies
            if rd in P and ra!=rd: P[ra]=P[rd]
            elif rd not in P: P.pop(ra,0)
            K.pop(ra,0) if rd not in K else K.__setitem__(ra,K[rd]); continue
        if op in(48,50,52,54,32,36,33,37):
            if ra in P and LO<=P[ra]+s16(w)<HI: O.append((fn,a,{48:'lfs',50:'lfd',52:'STFS',54:'STFD',32:'lwz',36:'STW',33:'lwzu',37:'STWU'}[op],P[ra]+s16(w)))
            if op in(32,33): K.pop(rd,0); P.pop(rd,0)
            continue
        if op==31 and x in(535,663,23,151):
            for q,o in((ra,rb),(rb,ra)):
                if q in K and LO<=K[q]+P.get(o,0)<HI: O.append((fn,a,{535:'lfsx',663:'STFSX',23:'lwzx',151:'STWX'}[x],K[q]+P.get(o,0)))
            if x==23: K.pop(rd,0); P.pop(rd,0)
            continue
        if op==18 and w&1 or op==19:
            for r in (0,3,4,5,6,7,8,9,10,11,12): K.pop(r,0); P.pop(r,0)
            continue
        if op in(31,34,40,42,58,7,8,13): 
            if op==31 and x in(444,28,124,476,60,316,24,536,792,824,26,954,922,986): K.pop(ra,0); P.pop(ra,0)
            else: K.pop(rd,0); P.pop(rd,0)
        elif op in(20,21,23,28,29,25,26,27): K.pop(ra,0); P.pop(ra,0)
    return O
import collections
R=scan(); H=collections.defaultdict(list)
for f,a,k,o in R: H[f].append((a,k,o))
for f,l in sorted(H.items()):
    s=[x for x in l if x[1].startswith('S')]
    if s: print('WRITES %x:'%f,' '.join('%x %s %x'%x for x in s[:12]))
print('readers only:',' '.join('%x'%f for f,l in sorted(H.items()) if not any(x[1].startswith('S') for x in l)))
