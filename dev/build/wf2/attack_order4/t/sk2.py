import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); from h4 import *; import skel
sc=Scene('r20'); m=sc.m; rows=skel.rows_of(sc,False); o2=skel.runall_(sc,rows)
for k in (0,1,5,7,8):
    f=sc.F[k]; nb,mask=skel.bones(f,rows[k]); print('figure',k,'bones',nb,'mask',['%08x'%x for x in mask])
    for e in f[-1:]:
        x=np.frombuffer(skel.piecesof(o2[(e[1]>>7)*144:],0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,12); y=np.frombuffer(skel.piecesof(m.arr(sc.pool+ROOM+(e[1]>>7)*144,((48*e[3]+127)//128)*36).tobytes(),0,0,e[3]),'>f4')[:12*e[3]].reshape(-1,12)
        with np.errstate(all='ignore'): d=np.abs(x.astype(float)-y).max(1); on=[bool(mask[(e[4]+b)>>5]>>(31-((e[4]+b)&31))&1) for b in range(e[3])]
        print('  entry',e,'on: biggest',max([d[i] for i in range(e[3]) if on[i]] or [0]),'off:',[(i,x[i][:2].tolist(),y[i][:2].tolist()) for i in range(e[3]) if not on[i]][:4])
