"""lampkind.py rec: casters of the lamp maps by kind: all / outside of one plane of the lamp's volume (which plane) / rest that touches no texel; list order"""
import sys, pickle, collections; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
rec=sys.argv[1]; show=len(sys.argv)>2; m=M(rec); R=pickle.load(open('@BO3@/build/wf2/shadow/%s_draws.pkl'%rec,'rb')); RR={}
for r in R: RR.setdefault(r['map'],[]).append(r)
def pl(v): c=[v[:,i] for i in range(4)]; return np.array([c[3]+c[0],c[3]-c[0],c[3]+c[1],c[3]-c[1],c[2],c[3]-c[2]])
k=1; i=0; T=collections.defaultdict(lambda:[0,0,0,0,0,0]); PLN=collections.Counter()
for o in draws(m,(9,)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; i=0; print('map',k) if show else 0; continue
    I=indices(o); r=RR[k][i]; i+=1; W=world(o,np.unique(I)); n=len(I)//3
    if W is None: continue
    P=pl(vpm(o).astype(np.float64)); d=W.astype(np.float64)@P[:,:3].T+P[:,3]; out=(d<0).all(0); t=T[k,r['kind']+(' skin' if r['skin'] else '')]; t[0]+=1; t[1]+=n
    if out.any(): t[2]+=1; t[3]+=n; PLN[k,'-x +x -y +y near far'.split()[int(np.flatnonzero(out)[0])]]+=1
    elif not r['own'] and not (r.get('cnt') and r['cnt'][0]): t[4]+=1; t[5]+=n
    if show: c=o.C[376:380].astype('>u4').tobytes(); c=np.frombuffer(c,'>f4').reshape(4,4); print('%3d %-12s tri %5d out %s own %d vo %x org %s box %s..%s'%(i-1,r['kind'],n,''.join('LRBTNF'[q] if out[q] else '.' for q in range(6)),r['own'],r['vo'],np.round(c[3,:3]).tolist(),np.round(W.min(0)).tolist(),np.round(W.max(0)).tolist()))
print('map, kind: draws tri | outside of a plane draws tri | rest without own texel'); [print(a,b) for a,b in sorted(T.items())]; print(PLN)
