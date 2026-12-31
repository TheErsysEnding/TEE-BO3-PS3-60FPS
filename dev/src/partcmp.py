"""partcmp.py name: evaluates the pictures of partpic.py: only pictures of the same kind (menu drawn already or not), without the pulsing menu fields"""
import sys, numpy as np, glob
from PIL import Image
S='@BO3@/logs/shots/'
for y in (0,90,180,270):
    P=[np.asarray(Image.open(glob.glob(S+sys.argv[1]+'_%d_%d%d_*.png'%(y,on,k))[0]).convert('RGB')).astype(int) for k,on in enumerate((1,0,1,0))]; on=(1,0,1,0)
    menu=[bool(np.abs(p[20:60,60:180]).max(2).mean()>60) for p in P]; out=[]
    for a in range(4):
        for b in range(a+1,4):
            if menu[a]!=menu[b]: continue
            d=np.abs(P[a]-P[b]).max(2)
            if menu[a]: d[:250,:300]=0; d[:140]=0; d[670:]=0
            out.append('%s/%s%s max %d >2: %d'%('neu' if on[a] else 'orig','neu' if on[b] else 'orig',' (Menue)' if menu[a] else '',d.max(),(d>2).sum()))
    print('Blick %3d | '%y+' | '.join(out))
