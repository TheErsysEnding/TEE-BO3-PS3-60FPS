import numpy as np
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
for rec in ('frame2','frame3'):
    z=np.load('bright_%s.npz'%rec); s=z['s']; d=z['d'].astype(np.uint16).view(np.float16).astype(np.float64)[...,:3]; h=z['d']; S=s[...,:3]; own=lin(S/255)*4
    y,x=np.nonzero((d>0).any(2)); r=d[y,x]/np.maximum(own[y,x],1e-9); full=(np.median(r,1)>.97)&(np.median(r,1)<1.03); y,x=y[full],x[full]; print(rec,len(y),'pixels with the full factor'); o=own[y,x]; v=d[y,x]; left=lin(S[y,np.maximum(x-1,0)]/255)*4; up=lin(S[np.maximum(y-1,0),x]/255)*4
    e=(v-o); lsb=2.**(np.floor(np.log2(np.maximum(v,1e-6)))-10); print('   chip - exact in steps of the half float: mean %.3f spread %.3f; largest %.1f'%((e/lsb).mean(),(e/lsb).std(),np.abs(e/lsb).max()))
    # does the left / upper neighbour leak in with 1/256?
    X=np.stack([(left-o).ravel(),(up-o).ravel(),o.ravel(),np.ones(o.size)],1); c,_,_,_=np.linalg.lstsq(X,e.ravel(),rcond=None); print('   part of the left neighbour %.5f, of the upper %.5f (1/256 = 0.00391), own value %.5f, constant %.6f'%tuple(c))
    # is the value a function of the own 8 bit code alone?
    T={}
    for k in range(3):
        for a,b in zip(S[y,x][:,k].astype(int),h[y,x][:,k].astype(int)): T.setdefault(a,{}); T[a][b]=T[a].get(b,0)+1
    m=[(a,T[a]) for a in sorted(T) if sum(T[a].values())>=6]; print('   codes with 6 or more values: %d, of them with one single half float: %d'%(len(m),sum(len(t)==1 for a,t in m))); print('   ',[(a,{'%.5f'%np.uint16(q).view(np.float16):n for q,n in t.items()},'exact %.5f'%(lin(a/255)*4)) for a,t in m[:6]])
    # number of bits of the linear value: how near is v/4*(2^n) to whole numbers (without LG2/EX2 noise it would be exact)
    for n in (8,10,12,14,16):
        q=v/4*(2**n-1); f=np.abs(q-np.round(q)); print('   %2d bits: mean distance to a whole number %.3f (0.25 = no such steps)'%(n,f.mean()),end=';')
    print()
