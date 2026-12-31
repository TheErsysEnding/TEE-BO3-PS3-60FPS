"""region1.py snap: words of the materials by the list they were found in: which field says the list?"""
from lists1 import *
G=pool(6)[0]; GS=set(G)
fd=u(0x195b7f0+6248); W=collections.defaultdict(set)
for f in (fd,u(0xe0be58)):
    vp=u(f+0xda2cc)
    for i,w in enumerate(lists(vp)):
        for k in range(min(w[1],3000)):
            h,l=u(w[0]+8*k,2); g=u(TAB+4*(h&0xfff)); W[i].add(g)
print('materials',len(G),'in pool',all(g in GS for L in W.values() for g in L))
for i in sorted(W):
    c=collections.Counter((u(g+20)>>14&31, u(g+20)>>19&31, u(g+20)>>24) for g in W[i]); print('list',i,'materials',len(W[i]),'v>>14&31, v>>19&31, v>>24:',c.most_common(12))
tab={}                                                   # index in the table for every material
for i in range(4096):
    g=u(TAB+4*i)
    if g in GS: tab[g]=i
print('in the table',len(tab)); 
# words +4..+20 of a few
for i in (0,14,19): 
    for g in sorted(W[i])[:3]: print(i,name(u(g)),'index %x'%tab.get(g,-1),['%08x'%x for x in u(g,10)])
F=collections.defaultdict(set)
for ts, i, q in passes_() if 0 else []: pass
