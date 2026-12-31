"""look4.py: how much do old and new darken the chimney, compared with the same chimney without a splat (frame3)"""
import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/'
a=np.array(Image.open(D+'shots/s_alt.png').convert('RGB')).astype(float); b=np.array(Image.open(D+'shots/s_neu.png').convert('RGB')).astype(float); r=np.fromfile(D+'out/f3/s45_00f80000_960x720_cA.raw',np.uint8).reshape(720,960,4)[:,:,1:4].astype(float)
# registration with the part of the chimney below the splat and the roof under it (y 190..225, x 338..410 of the live picture)
g=lambda m:m.sum(2); A=g(a); R=g(r); best=[]
for dy in range(-60,61):
    for dx in range(20,101):
        p=A[190:226,338:366]; q=R[190+dy:226+dy,338+dx:366+dx]
        if q.shape!=p.shape: continue
        best.append((np.corrcoef(p.ravel(),q.ravel())[0,1],dy,dx))
best.sort(reverse=True); print(best[:4]); _,dy,dx=best[0]
B=g(b); 
for y in range(108,226,6):
    o=[];n=[];z=[]
    for x in range(330,384,6):
        s=max(1,R[y+dy:y+dy+6,x+dx:x+dx+6].sum()); o.append(A[y:y+6,x:x+6].sum()/s); n.append(B[y:y+6,x:x+6].sum()/s); z.append(s/36)
    print(y,'old/free',' '.join('%4.2f'%v for v in o),' new/free',' '.join('%4.2f'%v for v in n),' free',' '.join('%3d'%v for v in z))
