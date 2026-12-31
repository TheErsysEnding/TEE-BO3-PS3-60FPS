"""pausgpu.py scene rounds "name=command,command" ...: time of the chip per drawing step in a scene frozen with the pause menu (scenes as in pausab.py). The scene stays paused if the last argument is stay, now = it is already paused"""
import sys,re,collections,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x','1','1','a=mark a']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from remote import send; from ps3 import *; import crowd,rsxs
SC=[(857,-5331,0),(857,-5331,90),(1400,-5335,180),(857,-5331,180),(1400,-5335,0),(1400,-5335,90),(857,-5331,45),(1400,-5335,270)]
now='now' in A; stay='stay' in A; A=[a for a in A if a not in ('now','stay')]; i,R=int(A[0]),int(A[1]); V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ')) for a in A[2:]]; NM=lambda k:'keine' if not k else rsxs.NAMES[k-1>>1] if k-1>>1<len(rsxs.NAMES) else str(k)
f=ftp(); D={n:[] for n,_ in V}; x,y,yaw=SC[i]
try:
    if not now: send(f,'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500'%(crowd.total(),x,y,yaw,x,y,yaw),20,1.5,6)
    for r in range(R):
        for n,c in (V if r%2==0 else V[::-1]):
            a=send(f,c+'; wait 300; gpu 1; wait 300; mark a; rsx 5000 200; mark b; gpu 0',30,1,1.8); (n0,t0),(n1,t1)=[(int(v[1]),int(v[2])) for v in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; time.sleep(.5); open(rsxs.L+'pg.rsx','wb').write(get(f,T+'tee_dump.bin')); S=rsxs.load('pg'); ft=(t1-t0)/(n1-n0); W=S[-1][0]-S[0][0]; q=collections.Counter()
            for u,v in zip(S,S[1:]): q[NM(u[3])]+=(v[0]-u[0])/W*ft
            q['Bild']=ft; D[n].append(q)
finally:
    print(send(f,V[0][1]+'; gpu 0'+('' if stay else '; pad 150 0008; wait 900')+'; where',12,1.5).strip()[-110:]); f.quit()
b=V[0][0]; K=sorted(set().union(*[q.keys() for L in D.values() for q in L]),key=lambda k:-sum(q[k] for q in D[b])); print('Szene %d, ms je Bild und Schritt, %d Durchgaenge (Unterschied zu %s, dahinter die Streuung)'%(i,R,b)); print('  %-24s %7s '%('',b)+' '.join('%16s'%n for n,_ in V[1:]))
for k in K:
    m=sum(q[k] for q in D[b])/R
    if m<.1: continue
    o=[]
    for n,_ in V[1:]: d=[p[k]-q[k] for p,q in zip(D[n],D[b])]; e=sum(d)/R; o.append('%7.2f (+-%4.2f) '%(e,(sum((z-e)**2 for z in d)/max(1,R-1)/R)**.5))
    print('  %-24s %7.2f '%(k,m)+' '.join('%16s'%z for z in o))
