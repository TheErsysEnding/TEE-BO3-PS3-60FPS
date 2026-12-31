"""trikind.py rec: what happens to the triangles of the shadow maps: facing away, no texel centre, touching a texel, owning a texel at the end"""
import sys,pickle,collections,numpy as np
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; R=pickle.load(open(D_+rec+'_draws.pkl','rb')); N=np.load(D_+rec+'_maps.npz')
S=collections.defaultdict(lambda: np.zeros(7,np.int64))
for r in R:
    if 'cnt' not in r: continue
    c=r['cnt']; S[(r['map'],r.get('kind'))]+=np.array([1,c[0],c[1],c[2],c[0]-c[1]-c[2],c[3],c[4]])
own={}
for k in range(6):
    i,t=N['i%d'%k].ravel(),N['t%d'%k].ravel(); q=i>=0; u=np.unique(i[q].astype(np.int64)<<32|t[q]); d=np.bincount((u>>32).astype(np.int64),minlength=len(R))
    for n in np.flatnonzero(d): own[(k,R[n].get('kind'))]=own.get((k,R[n].get('kind')),0)+int(d[n])
print('map kind draws triangles | away | no texel centre | touch a texel | own a texel at the end | samples')
for k in sorted(S,key=str): s=S[k]; print('%d %-12s %5d %7d | %6d | %6d | %6d | %6d | %8d'%(k[0],k[1],s[0],s[1],s[2],s[3],s[4],own.get(k,0),s[5]))
