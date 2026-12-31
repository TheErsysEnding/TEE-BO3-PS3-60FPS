import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/'
P=np.load(D+'shots/a_4.npy',mmap_mode='r').astype(float); F0,N,O,F1=P
x0,x1,y0,y1=326,378,104,196
A=1-(N[y0:y1,x0:x1,:].sum(2)+1)/(O[y0:y1,x0:x1,:].sum(2)+1)
S=1-(O[y0:y1,x0:x1,:].sum(2)+1)/(F0[y0:y1,x0:x1,:].sum(2)+1)
c=lambda m:np.repeat(np.repeat(np.clip(m*255*1.5,0,255).astype(np.uint8),9,0),9,1)
Image.fromarray(np.concatenate([c(A),c(S)],1)).save(D+'out/look8.png')
for y in range(108,192,6): print(y,' '.join('%3d'%round(100*A[y-y0:y-y0+3,x-x0:x-x0+3].mean()) for x in range(330,372,3)),' | alpha channel old',' '.join('%2d'%O[y,x,0] for x in range(333,372,4)),' new',' '.join('%2d'%N[y,x,0] for x in range(333,372,4)),' free',' '.join('%2d'%F0[y,x,0] for x in range(333,372,4)))
