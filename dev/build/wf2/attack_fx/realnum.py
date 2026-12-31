"""realnum.py: which material numbers the 261 effect materials of the map really have"""
from lib import *
R=mats(); C=collections.defaultdict(collections.Counter)
for (t,d,k,l,f),nm in R.items():
    C['d'][tuple(round(x,4) for x in d)]+=len(nm); C['k'][round(k[0],3)]+=len(nm); C['kyzw'][k[1:]]+=len(nm); C['l'][tuple(round(x,4) for x in l)]+=len(nm); C['f'][f]+=len(nm)
for n,c in C.items(): print(n,len(c),sorted(c.items(),key=lambda x:-x[1])[:60])
