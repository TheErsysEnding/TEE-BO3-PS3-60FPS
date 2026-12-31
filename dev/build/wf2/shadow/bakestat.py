"""bakestat.py rec: sizes of the fixed-model casters of the sun maps: indices, corner range, distinct corners; what the list cache would hold"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; from bake import keep,texpos
rec=sys.argv[1]; d=float(sys.argv[2]) if len(sys.argv)>2 else 1/64; m=M(rec); k=-1; L=[]
for o in draws(m,(8,)):
    if isinstance(o,tuple): continue
    if not o.prim: k+=1; continue
    if skinned(o) or (o.C[376:380]==np.eye(4,dtype='>f4').view('>u4').astype(np.uint32)).all(): continue
    I=indices(o)
    if I is None: continue
    u,inv=np.unique(I,return_inverse=True); q=texpos(o,u); T=inv.reshape(-1,3).astype(np.int64); out=np.zeros(len(T),np.int64); keep(q[0],q[1],T,d,1 if o.G.get(0x183c) else 0,out); L.append((k,len(T),int((out==0).sum()),int(I.min()),int(I.max()),len(u),o.G.get(0x1ff0),o.R[0][0]))
L=np.array(L); print(rec,'margin',d)
for k in (0,1):
    a=L[L[:,0]==k]; print('map',k,'draws',len(a),'triangles',a[:,1].sum(),'->',a[:,2].sum(),'; largest draws (triangles, left, min index, max index, corners):',a[np.argsort(-a[:,1])][:6,1:6].tolist()); print('  min index not 0:',(a[:,3]!=0).sum(),' first index of the range not 0:',(a[:,7]!=0).sum())
    for lim in (0,4,8,12,16,24,32,48): b=a[a[:,1]>=lim]; print('   only draws with >= %d triangles: %d draws, saves %d triangles; list bytes at 128: %d'%(lim,len(b),(b[:,1]-b[:,2]).sum(),((b[:,2]*6+127)//128*128).sum()))
    for lim in (512,1024,2048,3072,4096): b=a[a[:,1]<=lim]; print('   only draws with <= %d triangles: %d of %d draws, saves %d; corners up to %d'%(lim,len(b),len(a),(b[:,1]-b[:,2]).sum(),b[:,4].max()+1))
