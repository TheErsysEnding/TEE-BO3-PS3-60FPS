"""cells.py rec [map]: how many casters are left when only those are drawn whose light-space rectangle touches a cell of the map that a visible point can read (cells of N x N texels); quadtree = the draw uses ONE answer, that of the smallest cell of a quadtree that holds its rectangle"""
import sys,pickle,numpy as np
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; k=int(sys.argv[2]) if len(sys.argv)>2 else 1; R=[r for r in pickle.load(open(D_+rec+'_draws.pkl','rb')) if r['map']==k]; r=np.load(D_+'%s_read%d.npy'%(rec,k)); S=r.shape[0]
print(rec,'map',k,'draws',len(R),'triangles',sum(q['idx'] for q in R)//3)
for N in (32,64,128,256):
    g=r.reshape(S//N,N,S//N,N).any((1,3)); n=S//N; c=[0,0]; t=[0,0]; miss=0
    for q in R:
        if 'box' not in q: c[0]+=1; c[1]+=1; t[0]+=q['idx']//3; t[1]+=q['idx']//3; continue
        x0,y0,x1,y1=[v/N for v in q['box'][:4]]; a0,b0,a1,b1=int(np.floor(x0)),int(np.floor(y0)),int(np.floor(x1)),int(np.floor(y1))
        if a1<0 or b1<0 or a0>=n or b0>=n: continue
        a0,b0,a1,b1=max(a0,0),max(b0,0),min(a1,n-1),min(b1,n-1)
        if g[b0:b1+1,a0:a1+1].any(): c[0]+=1; t[0]+=q['idx']//3
        s=0
        while (a0>>s)!=(a1>>s) or (b0>>s)!=(b1>>s): s+=1
        if g[(b0>>s)<<s:((b0>>s)+1)<<s,(a0>>s)<<s:((a0>>s)+1)<<s].any(): c[1]+=1; t[1]+=q['idx']//3
    print('  cell %3d texels: %3d of %3d cells are read | left with a bit mask: %4d draws %6d tri | with one quadtree answer: %4d draws %6d tri'%(N,g.sum(),g.size,c[0],t[0],c[1],t[1]))
