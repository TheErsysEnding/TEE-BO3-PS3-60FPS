import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/shots/'
a=np.array(Image.open(D+'s_alt.png').convert('RGB')).astype(float); b=np.array(Image.open(D+'s_neu.png').convert('RGB')).astype(float)
# ratio of blocks 4x4: sum new / sum old (all colours)
for y in range(108,200,4):
    print(y,' '.join('%4.2f'%(b[y:y+4,x:x+4].sum()/max(1,a[y:y+4,x:x+4].sum())) for x in range(328,376,4)),' | ',' '.join('%3d'%a[y:y+4,x:x+4].mean() for x in range(328,376,4)))
