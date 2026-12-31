"""an.py x/r.txt : largest difference per number group of the last mk.py run (x/cases.pkl)"""
from lib import *
L=pickle.load(open(HERE+'x/cases.pkl','rb')); G=[collections.defaultdict(lambda:[0,0,0]) for _ in range(6)]; N=['template','desat','glow','levels','oldscale','engine']
for z in open(HERE+sys.argv[1]).read().split('\n'):
    q=z.split()
    if z.startswith('#') or len(q)<13: continue
    c=L[int(q[0])][0]; m=int(q[3]); big=sum(int(x) for x in q[5:9])
    if len(sys.argv)>2 and str(c[3]) in sys.argv[2:]: continue
    for i,k in enumerate((c[0],c[1][0],c[2][0],c[3],c[4][0],c[5])): g=G[i][k]; g[0]=max(g[0],m); g[1]+=big; g[2]+=int(q[2])
for n,g in zip(N,G): print(n,{k:tuple(v) for k,v in sorted(g.items(),key=str)})
