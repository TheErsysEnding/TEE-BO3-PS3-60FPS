import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/'
a=np.array(Image.open(D+'shots/s_alt.png').convert('RGB')).astype(int); r=np.fromfile(D+'out/f3/s45_00f80000_960x720_cA.raw',np.uint8).reshape(720,960,4)[:,:,1:4].astype(int)
x0,x1,y0,y1=200,500,0,330; c=lambda m:np.clip(m[y0:y1,x0:x1]*3,0,255).astype(np.uint8)
im=Image.fromarray(np.concatenate([c(a),c(r)],1)); im.resize((im.width*2,im.height*2),0).save(D+'out/look5.png')
