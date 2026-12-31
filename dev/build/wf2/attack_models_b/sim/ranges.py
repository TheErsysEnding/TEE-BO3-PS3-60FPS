"""ranges.py: from which memory does the filter read (get.log): indices and corners by 1 MB"""
import sys,collections
T=collections.defaultdict(collections.Counter); lo={};hi={}
for f in sys.argv[1:]:
    for l in open(f):
        ea,n,tag,k=l.split(); ea=int(ea,16); n=int(n,16); tag=int(tag); c='idx' if 1<=tag<=8 else 'pos' if 9<=tag<=16 else 'other'
        T[c][ea>>20]+=n; lo[c]=min(lo.get(c,1<<32),ea); hi[c]=max(hi.get(c,0),ea+n)
for c in T: print(c,'%x..%x'%(lo[c],hi[c]),sum(T[c].values()),' '.join('%x:%dK'%(k,v>>10) for k,v in sorted(T[c].items())))
