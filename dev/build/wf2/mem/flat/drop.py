"""drop.py rec: which words of the lists are left out by flat (repeated values), by command register and step"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
import flat
from frame import *
rec=sys.argv[1]; m=Mem(rec); O=flat.Out(); cur=None; D=collections.Counter(); N=collections.Counter(); T=collections.Counter(); LW=collections.Counter(); LD=collections.Counter()
for li,a,w,V,inc in flat.lists(m):
    if li<0: continue
    if li!=cur: O.fresh(); cur=li
    if isinstance(w,str):
        if w=='nop': D['empty',inc]+=1
        elif w=='call': D['call',False]+=1
        elif w=='ret': D['ret',True]+=1
        continue
    r=O.cmd(w,V); b=1+len(V); l=sum(1+len(x) for _,x in r); me=w&0xfffc
    if 0x1a00<=me<0x1c00: k='texture unit'
    elif 0x1680<=me<0x16c0: k='vertex data address'
    elif 0x1740<=me<0x1780: k='vertex format'
    elif 0xb80<=me<0xc00: k='vertex program'
    else: k='%04x'%me
    D[k,inc]+=b-l; N[k,inc]+=1; T[k,inc]+=b; LW[li]+=b; LD[li]+=b-l
print(rec,'words left out by register (left out / all words, number of commands), in a called block or in the list itself')
for (k,inc),v in D.most_common(45): print('  %-22s %-8s %6d of %6d  (%d commands)'%(k,'block' if inc else 'list',v,T[k,inc],N[k,inc]))
print('sum',sum(D.values()))
