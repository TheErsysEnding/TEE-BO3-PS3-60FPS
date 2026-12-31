"""posweld.py rec: steps 8, 9, 12 read only the position. How many transforms (queue of 24) are needed now, with every index replaced by the first corner at the same position (same xyz, same array), and with the best order of the triangles;
flat triangles (two corners at the same place) that could be left out. By kind of draw (world / model / figure)"""
import sys, collections; sys.path[:0]=['@BO3@/build/wf2/mem','@BO3@/build/wf2/shadow']; from sm import *; from vcache import fifo, tipsify, greedy
rec=sys.argv[1]; m=M(rec); MEMO={}; T=collections.defaultdict(collections.Counter)
def raw(d,k,u):
    f=d.G.get(0x1740+4*k,2); o=d.G.get(0x1680+4*k,0); n=f>>4&15; s=f>>8&255; z={(5,4):6,(2,4):12,(2,3):12}.get((f&15,n),n*2) if k==0 else {(4,4):4,(7,4):4,(3,2):4}.get((f&15,n),4*n); b=ea(d.m,o&0x7fffffff,o>>31); lo,hi=int(u.min()),int(u.max()); a=d.m.arr(b+lo*s,(hi-lo)*s+z,'u1')
    return None if a is None else a[((u-lo)*s)[:,None]+np.arange(z)[None]]
def rep(rows,u):
    v=np.ascontiguousarray(rows); q=v.view(np.dtype((np.void,v.shape[1]))).reshape(-1); _,first,inv=np.unique(q,return_index=True,return_inverse=True); return first[inv.reshape(-1)]
bytes_={}
for d in draws(m,(8,9,12)):
    if isinstance(d,tuple) or not d.prim or d.prim!=5: continue
    at=tuple(k for k in range(16) if d.G.get(0x1740+4*k,2)>>4&15); a=d.G[0x181c]+2*d.R[0][0]; key=(a,sum(q for _,q in d.R),at,d.G.get(0x1680)); kind='figure' if 14 in at else 'alpha' if 8 in at else 'world' if (d.G.get(0x1680)&0x7fffffff)>=0x4100000 and (d.G.get(0x1680)&0x7fffffff)<0x4700000 else 'model'
    if key not in MEMO:
        I=indices(d); u,J=np.unique(I,return_inverse=True); J=J.astype(np.int64).reshape(-1); R=[raw(d,k,u) for k in at]; p=rep(np.concatenate(R,1),u); q=p[J].reshape(-1,3); fl=(q[:,0]==q[:,1])|(q[:,1]==q[:,2])|(q[:,0]==q[:,2]); Q=q[~fl]
        r={'tri':len(I)//3,'uniq':len(u),'pos':len(np.unique(p)),'now':fifo(J,24),'weld':fifo(Q.reshape(-1),24) if len(Q) else 0,'flat':int(fl.sum())}; b=r['weld']
        if len(Q):
            K=np.unique(Q.reshape(-1),return_inverse=True)[1].astype(np.int64).reshape(-1)
            for fn in (tipsify,greedy): b=min(b,fifo(K.reshape(-1,3)[fn(K,int(K.max())+1,24)].reshape(-1),24))
        r['best']=b; MEMO[key]=r; bytes_[key]=2*len(I)
    r=MEMO[key]; t=T[d.step,kind]
    for k,v in r.items(): t[k]+=v
    t['draws']+=1
S=collections.defaultdict(collections.Counter)
for (s,k),t in sorted(T.items()): S[s]+=t; S['all']+=t; print('step %2d %-7s draws %5d tri %6d corners %6d different positions %6d | transforms now %6d, same positions together %6d, + best order %6d | flat %d'%(s,k,t['draws'],t['tri'],t['uniq'],t['pos'],t['now'],t['weld'],t['best'],t['flat']))
for s,t in S.items(): print('step',s,dict(t))
print('different index lists %d, %d KB'%(len(bytes_),sum(bytes_.values())/1024))
