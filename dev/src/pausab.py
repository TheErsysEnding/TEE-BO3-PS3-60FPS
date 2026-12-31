"""pausab.py scenes rounds "name=command,command" ...: compares switches in a scene frozen with the pause menu (round 20, places and views change). The processor has nothing to do there, the time per picture is the time of the chip, and it hardly scatters.
scene list: place x y and yaw.  fire=1 in front: freeze while the Death Machine is firing"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from abw import *; import hold,give,crowd,math
FIRE=ARG[0]=='fire'; ARG=ARG[1:] if FIRE else ARG; N,R=int(ARG[0]),int(ARG[1]); V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ')) for a in ARG[2:]]
SC=[(857,-5331,0),(857,-5331,90),(1400,-5335,180),(857,-5331,180),(1400,-5335,0),(1400,-5335,90),(857,-5331,45),(1400,-5335,270)]
f=ftp(); g=give.load(f,'minigun') if FIRE else 0; A={n:[] for n,_ in V}
try:
    for i in range(N):
        x,y,yaw=SC[i%len(SC)]; send(f,'w32 %x 1f4; tp %d %d 128 0 %d; wait %d; '%(crowd.total(),x,y,yaw,9000 if FIRE else 4000)+('scall %x; wait 900; tp %d %d 128 0 %d; %s; wait %d; '%(g,x,y,yaw,hold.cmd(f,0x800),900+130*i) if FIRE else 'tp %d %d 128 0 %d; wait 300; '%(x,y,yaw))+'pad 150 0008; wait 1500'+('; '+hold.cmd(f,0) if FIRE else ''),40,1.5,12 if FIRE else 6)
        D=abw(f,V,R,1000,250,quiet=True); m=[sum(D[n])/len(D[n]) for n,_ in V]; s=[(sum((v-q)**2 for v in D[n])/max(1,len(D[n])-1)/len(D[n]))**.5 for q,(n,_) in zip(m,V)]
        for (n,_),q in zip(V,m): A[n].append(q)
        print('Szene %d (%d %d, Blick %d): '%(i,x,y,yaw)+'  '.join('%s %.2f%s'%(n,q,'' if k==0 else ' (%+.2f)'%(q-m[0])) for k,((n,_),q) in enumerate(zip(V,m)))+'   Streuung %.2f'%max(s),flush=True); send(f,'pad 150 0008; wait 900',10,1.5)
finally: print(send(f,hold.cmd(f,0)+'; '+V[0][1]+'; where',15,1.5).strip()[-120:]); f.quit()
b=A[V[0][0]]
for n,_ in V: d=[p-q for p,q in zip(A[n],b)]; m=sum(d)/len(d); s=(sum((v-m)**2 for v in d)/max(1,len(d)-1)/len(d))**.5; print('%-14s %.2f ms  Unterschied %+.2f +- %.2f ms ueber %d Szenen'%(n,sum(A[n])/len(A[n]),m,s,len(d)))
