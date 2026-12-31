"""chkone.py: do the recorded vertices agree with the marks 'one picture' and 'white mask' of the materials (live.pkl)?"""
from fxlib import *; import contextlib, io
from fxdef7 import out,MI
L={x[0]:x for x in pickle.load(open(D+'x/live.pkl','rb'))}; C=collections.Counter(); px=collections.Counter(); MK={k:{(d[0],d[1]):d for d in json.load(open(D+'x/mk%d.json'%k))['draws']} for k in (2,3)}
for k,no,h,n,one,f0,t0,ms in out:
    ok=[L[m][4] for m in ms if m in L]; w=[L[m][3] for m in ms if m in L]; d=MK[k][36,no]
    c='no material' if not ok else 'marked one' if all(ok) else 'not marked' if not any(ok) else 'mixed'; q='same' if one or f0 else 'blends'; C[c,q]+=1; px[c,q]+=n
    if w: C['white mark' if all(w) else 'no white mark','mask is white' if d[4] else 'other mask']+=1
    if c=='marked one' and q=='blends': print('WRONG',k,no,h,[MI[m][1] for m in ms])
    if c in ('no material','not marked') and q=='same' and n>20000: print('not marked although the same',k,no,h[:8],n,[MI[m][1] for m in ms])
print(C); print(px)
