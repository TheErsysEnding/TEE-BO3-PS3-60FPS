"""pausefps.py: does the game draw the 3D picture again while it is paused?  Time per picture in the pause menu with the changed drawing of the figures on and off (counts only if the scene is really drawn)"""
import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *
f=ftp(); sw=lambda on:'w32 1b7e508 %x; w32 2552460 %x'%((0x379b00 if on else 0x379a80,)*2)
send(f,'tp 857 -5331 128 0 %s; wait 1500; pad 150 0008; wait 2500'%(A[0] if A else '0'),30,3)
try:
    t='repeat 6; '+'; '.join('%s; wait 300; mark %s; wait 1200; mark %s'%(sw(on),'nu'[on],'nu'[on]) for on in (1,0,0,1))+'; next'; a=send(f,t,60,1.5,37)
    M=[(x[1],int(x[2]),int(x[3])) for x in re.finditer(r'mark (\w) n=(\d+) t=(\d+)',a)]; R={'n':[], 'u':[]}
    for (k,n0,t0),(k1,n1,t1) in zip(M[::2],M[1::2]): assert k==k1; R[k].append((t1-t0)/(n1-n0))
    for k,n in(('u','Figuren neu'),('n','Figuren alt')): v=R[k]; m=sum(v)/len(v); print('%-12s %.2f ms = %.1f FPS   (%s)'%(n,m,1000/m,' '.join('%.1f'%x for x in v)))
finally: print(send(f,sw(1)+'; pad 150 0008; wait 800; where',20,2).strip()[-90:]); f.quit()
