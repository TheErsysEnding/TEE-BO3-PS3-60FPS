"""share of the drawn sprite pixels that a grid of G x G cells over the picture of a sprite would leave (cell kept when one of its drawn pixels has alpha > 0), and blocks of the screen"""
import numpy as np, sys, collections
T=np.fromfile('px3.tri','<f4').reshape(-1,40); H=T[:,:4].copy().view('<u4'); P=np.memmap('px3.pix','<u8',mode='r')
tri=(P>>np.uint64(37)).astype(np.int64); al=(P>>np.uint64(8)&np.uint64(255)).astype(np.int32); x=(P>>np.uint64(27)&np.uint64(1023)).astype(np.float64)+.5; y=(P>>np.uint64(17)&np.uint64(1023)).astype(np.float64)+.5
o=np.argsort(tri,kind='stable'); st=np.searchsorted(tri[o],np.arange(len(T)+1)); GR=(1,4,8,16,32,64,128); A=collections.defaultdict(float); per=[]
for t in range(0,len(T)-1):
    if H[t,3]%2 or H[t,1]!=H[t+1,1]: continue
    a=o[st[t]:st[t+1]]; b=o[st[t+1]:st[t+2]]; n=len(a)+len(b)
    if n==0: continue
    U=[];V=[];W=[]
    for k,s in ((t,a),(t+1,b)):
        if not len(s): continue
        q=T[k].astype(np.float64); X=q[[4,16,28]]; Y=q[[5,17,29]]; R=q[[6,18,30]]; u=q[[8,20,32]]; v=q[[9,21,33]]; M=np.linalg.pinv(np.array([X,Y,[1,1,1]]).T); r=M@R; pu=M@(u*R); pv=M@(v*R); d=r[0]*x[s]+r[1]*y[s]+r[2]; U.append((pu[0]*x[s]+pu[1]*y[s]+pu[2])/d); V.append((pv[0]*x[s]+pv[1]*y[s]+pv[2])/d); W.append(s)
    U=np.concatenate(U); V=np.concatenate(V); s=np.concatenate(W); q=np.concatenate([T[t],T[t+1]]); uu=q[[8,20,32,48,60,72]]; vv=q[[9,21,33,49,61,73]]; u0,u1,v0,v1=uu.min(),uu.max(),vv.min(),vv.max(); c=(al[s]>0)
    row=[H[t,1],t,n,c.mean()]
    for G in GR:
        i=np.clip(((U-u0)/max(u1-u0,1e-9)*G).astype(int),0,G-1); j=np.clip(((V-v0)/max(v1-v0,1e-9)*G).astype(int),0,G-1); z=j*G+i; occ=np.bincount(z,c,G*G)>0; row.append(occ[z].mean()); row.append(int((np.bincount(z,minlength=G*G)>0).sum()*0+occ.sum()))
    for e in (2,4,8,16):
        z=(y[s].astype(int)//e)*1024+x[s].astype(int)//e; occ=np.bincount(z,c,1<<20)>0; row.append(occ[z].mean())
    per.append(row)
P_=np.array([[float(z) for z in r] for r in per]); n=P_[:,2]
print('sprites',len(P_),'pixels',int(n.sum()),' useful %.3f'%((n*P_[:,3]).sum()/n.sum()))
def out(name,m):
    if not m.any(): return
    k=n[m]; print('%-26s %4d sprites %8d pixels, useful %.3f | '%(name,m.sum(),k.sum(),(k*P_[m,3]).sum()/k.sum())+'  '.join('%dx%d %.3f'%(G,G,(k*P_[m,4+2*i]).sum()/k.sum()) for i,G in enumerate(GR))+' | screen blocks '+'  '.join('%d %.3f'%(e,(k*P_[m,4+2*len(GR)+i]).sum()/k.sum()) for i,e in enumerate((2,4,8,16)))+' | cells '+' '.join('%.0f'%((P_[m,5+2*i]).mean()) for i in range(len(GR))))
for lim in (0,2000,10000,30000,60000): out('sprites over %d px'%lim,n>lim)
for d in np.unique(P_[:,0]):
    m=P_[:,0]==d
    if n[m].sum()>50000: out('draw %d'%d,m)
np.save('occ3.npy',P_)
