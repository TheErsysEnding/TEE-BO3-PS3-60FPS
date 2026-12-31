"""left.py new.bin list: the big draws of the plain program that the new list still writes itself: how many triangles are needed, how far apart are the corners -> why not in the common draw"""
import sys; B=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/mesh'); from cmpmesh import *
m,D,Z,nw,end,c=run2(B[0],int(B[1])); C=collections.Counter(); S=collections.Counter(); ex={}
G0=dict((k,v) for k,v in Z[0][0].items()); pos=[z[5] for z in Z]
for i,d in enumerate(D):
    if d[2]<64 or d[9]!=0x304e7950: continue
    if d[3] is None: C['index list in the chip']+=1; S['index list in the chip']+=d[2]//3; ex.setdefault('index list in the chip',[]).append((i,d[2]//3)); continue
    T=d[3].reshape(-1,3); u,inv=np.unique(T,return_inverse=True); X,Y,H=corners(d,u); out=np.zeros(len(T),np.int64); check(X,Y,inv.reshape(-1,3).astype(np.int64),1 if d[6] else 0,.004+1/128.,out); t=int((out==0).sum()); U=np.unique(T[out==0]) if t else np.zeros(1); r=int(U.max()-U.min()+1)
    G=dict(d[13]); diff=[k for k in set(G)|set(G0) if k not in UN and k not in (0x1680,0x1740,0x1ea0,-1) and k not in NOUSE and G.get(k)!=G0.get(k)]
    why='stream %x'%(d[14] or 0) if d[14]!=0x10845 else 'before the first' if i<pos[0] else 'over 1024 needed' if t>1024 else 'corners apart' if r>4800 else 'needs nothing' if not t else 'state '+' '.join('%x'%k for k in diff) if diff else 'short list' if len(T)==t else 'other'
    C[why]+=1; S[why]+=len(T); ex.setdefault(why,[]).append((i,len(T),t,r))
for k,v in C.most_common(): print('%-20s %4d draws %6d triangles, first (draw, triangles, needed, range): %s'%(k,v,S[k],ex[k][:6]))
