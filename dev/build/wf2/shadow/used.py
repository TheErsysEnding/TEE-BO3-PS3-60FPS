"""used.py rec: which draws own texels that visible pixels read (marks.bin of the marked simulator)"""
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf2/shadow'); import numpy as np
D='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; Q=np.load(D+rec+'_maps.npz'); R=pickle.load(open(D+rec+'_draws.pkl','rb')); K=np.fromfile(D+'sim/marks.bin','u1')
MP=((0x1bb0000,0,1024,4096),(0x1bb0000,1024,1024,4096),(0x17b0000,0,512,2048),(0x18b0000,0,512,2048),(0x19b0000,0,512,2048),(0x1ab0000,0,512,2048)); T=lambda q:sum(r['idx'] for r in q)//3
for k,(off,y0,n,p) in enumerate(MP):
    o=(off+y0*p-0x1780000)//4; u=K[o:o+n*p//4].reshape(n,p//4)[:,:n]; i=Q['i%d'%k]; ow=np.bincount(i[(u>0)&(i>=0)],minlength=len(R)); L=[(j,r) for j,r in enumerate(R) if r['map']==k]
    ys,xs=np.nonzero(u); 
    a=[r for j,r in L if r.get('own',0)>0]; b=[r for j,r in L if ow[j]>0]
    print('map %d: texels read %.1f%% of the map (opaque %.1f%%, transparent %.1f%%, other %s), box x %s y %s | draws %d tri %d; own a texel %d tri %d; own a texel that is read %d tri %d'%(k,100*(u>0).mean(),100*(u&2>0).mean(),100*(u&4>0).mean(),(u&9>0).sum(),(xs.min(),xs.max()) if len(xs) else 0,(ys.min(),ys.max()) if len(ys) else 0,len(L),T([r for j,r in L]),len(a),T(a),len(b),T(b)))
    np.save(D+'%s_read%d.npy'%(rec,k),u)
