"""hitseries.py [rounds] [pictures]: time of every single picture without and with fire at the single zombie (limit lifted): median, slow pictures, and how the time runs after a shot"""
import sys; sys.path.insert(0,'@BO3@/src'); B=sys.argv[1:]; sys.argv=['x']
from onehit import *; import numpy as np
f=ftp(); n=int(B[0]) if B else 3; k=int(B[1]) if len(B)>1 else 150; R={0:[],1:[]}
for i in range(n):
    for fire in ((0,1) if i%2==0 else (1,0)):
        a=send(f,'%s; %s; '%(crowd.HOME,CLIP)+(hold.cmd(f,0x800)+'; ' if fire else '')+'wait 300; repeat %d; mark a; next; '%(k+1)+hold.cmd(f,0)+'; wait 300; where',k/25+15,1,k/60+1)
        L=pics(a); R[fire].append(L); print('%d %-6s %d Bilder, Mittel %.1f, Median %.1f, 95%% %.1f, laengstes %.0f ms, ueber 25 ms: %d'%(i+1,'Feuer' if fire else 'ohne',len(L),np.mean(L),np.median(L),np.percentile(L,95),max(L),sum(x>25 for x in L)),flush=True)
        if fire: print('   ',' '.join('%d'%x for x in L[:90]))
for i,t,h,hp,p,o in zeds(f):
    if t==18: print('Zombie',i,'Gesundheit %08x Ort %d %d %d'%(hp,*p))
f.quit()
