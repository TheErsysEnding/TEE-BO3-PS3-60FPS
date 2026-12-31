import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/'
a=np.array(Image.open(D+'shots/s_alt.png').convert('RGB')); b=np.array(Image.open(D+'shots/s_neu.png').convert('RGB'))
L=[a,b]
for k in (2,3):
    r=np.fromfile(D+'out/f%d/s45_00f80000_960x720_cA.raw'%k,np.uint8).reshape(720,960,4); print(k,r[150,350],r[100,350],r[100,400]); L.append(r[:,:,1:4])
print('live',a[150,350],a[100,350],a[100,400])
x0,x1,y0,y1=300,420,70,220; z=4; c=lambda m:np.repeat(np.repeat(np.clip(m[y0:y1,x0:x1].astype(int)*2,0,255).astype(np.uint8),z,0),z,1)
Image.fromarray(np.concatenate([c(m) for m in L],1)).save(D+'out/look3.png')
