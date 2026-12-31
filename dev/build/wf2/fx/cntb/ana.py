"""ana.py: how many pixels of step 36 that ask for a soft edge get the factor 1 (the scene is farther behind the sprite than the fade distance)?  own = per pixel, draw = one limit for the whole draw (stored depth, as a depth bounds test could decide it), box = also what is lost"""
import numpy as np
T=np.dtype([('d','<u4'),('v','<u4'),('z','<u4'),('two','<f4'),('own','<f4'),('s','<f4'),('zf','<u4'),('xy','<u4')]); near=3.9375
for f in ('frame2','frame3'):
    a=np.fromfile('@BO3@/build/wf2/fx/cntb/%s.bin'%f,T); soft=a[a['s']!=0]; print(f,'pixels',len(a),'with a soft edge',len(soft),'float depth',np.unique(a['zf']),'s',np.percentile(soft['s'],[0,10,50,90,100]),'own',np.percentile(soft['own'],[0,50,100]))
    v=(soft['v']<<7).astype('<u4').view('<f4').astype('f8'); ds=near/np.maximum(v,1e-9); do=near/np.maximum(soft['own'].astype('f8'),1e-9); fac=(ds-do)*soft['s']; print('  scene distance',np.percentile(ds,[1,50,99]),'own',np.percentile(do,[1,50,99]),'factor',np.percentile(fac,[1,10,25,50,75,90]))
    one=fac>=1; print('  factor 1 per pixel: %.1f %%'%(100*one.mean()),' 0: %.1f %%'%(100*(fac<=0).mean()))
    n=0; R=[]
    for d in np.unique(soft['d']):
        q=soft['d']==d; lim=(do[q]+1/soft['s'][q]).max(); c=int((ds[q]>=lim*1.0001).sum()); n+=c; R.append((int(q.sum()),c,int(d)))
    print('  factor 1 with one limit per draw: %.1f %% (%d of %d) in %d draws'%(100*n/len(soft),n,len(soft),len(R))); R.sort(reverse=True); print('   largest draws (pixels, cheap, number)',R[:14])
    k=0
    for m in (500,1000,2000,4000,8000): b=[r for r in R if r[1]>=m]; print('   draws with at least %d cheap pixels: %d, cheap pixels %d'%(m,len(b),sum(r[1] for r in b)))
