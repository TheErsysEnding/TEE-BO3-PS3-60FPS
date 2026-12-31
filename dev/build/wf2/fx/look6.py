import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/'
P=np.load(D+'shots/a_4.npy',mmap_mode='r'); print(P.shape)
s=np.array(Image.open(D+'shots/s_alt.png').convert('RGB')); sn=np.array(Image.open(D+'shots/s_neu.png').convert('RGB'))
x0,x1,y0,y1=200,500,0,330; c=lambda m:np.clip(m[y0:y1,x0:x1].astype(int)*3,0,255).astype(np.uint8)
L=[s,sn]+[np.array(P[i])[:,:,1:4] for i in range(len(P))]
im=Image.fromarray(np.concatenate([np.concatenate([c(m) for m in L[:3]],1),np.concatenate([c(m) for m in L[3:6]],1)],0)); im.save(D+'out/look6.png'); print(im.size)
for i in range(len(L)):
    print(i,[int((np.abs(L[i].astype(int)-L[j].astype(int)).max(2)>2).sum()) for j in range(len(L))])
