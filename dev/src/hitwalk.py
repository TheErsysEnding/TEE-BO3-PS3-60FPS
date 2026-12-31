"""hitwalk.py rounds [seconds] [name] [limit 0/1]: the single zombie walks towards the player from about 400 units, in turns from both ends of the street, without and with fire (every shot hits).
Exact time of every picture (recorder tl.S); mean time by the distance from the last hit"""
import sys; sys.path.insert(0,'@BO3@/src'); C=sys.argv[1:]; sys.argv=['x']
from timeline import *
def place(f,z,side):
    a=send(f,'r32 %x 3'%(E+SE*z+432),10,1); P=[struct.unpack('>f',bytes.fromhex(x))[0] for x in re.search(r'^[0-9a-f]{8}: ((?:[0-9a-f]{8} ?){3})',a,re.M)[1].split()]
    x=min(1400,P[0]+400) if side else max(720,P[0]-400); y=-5335; import math; return 'tp %.0f %.0f 128 2 %.0f'%(x,y,math.degrees(math.atan2(P[1]-y,P[0]-x))),P,abs(P[0]-x)
def block(f,z,side,fire,sec):
    S,P,d=place(f,z,side); k=hold.cmd(f,0x800); o=hold.cmd(f,0)
    send(f,'w32 %x 7fff7fff; %s; %s; wait 500; '%(E+SE*z+540,S,CLIP)+(k+'; ' if fire else '')+'wait 150; w32 %x 0; wait %d; '%(RING,sec*1000)+o,sec+15,1,sec); n,R=ring(f); dt,h,s=table(R); return dt,h,s,d,R
if __name__=='__main__':
    n=int(C[0]); sec=float(C[1]) if len(C)>1 else 5; f=ftp(); z=one(f); M={0:[],1:[]}; D={}; X=[]
    if len(C)>3: send(f,'w32 25e2190 %x; w32 25dd4b0 %x'%((0x1000000,60) if C[3]=='1' else (0,0)),10,1)
    install(f,z)
    try:
        for i in range(n):
            for fire in ((0,1) if i%2==0 else (1,0)):
                for side in ((1,0) if place(f,z,1)[1][0]<1100 else (0,1)):
                    dt,h,s,d,R=block(f,z,side,fire,sec); M[fire].append((side,np.mean(dt))); X.append((fire,side,R))
                    print('%d %-5s Seite %d Abstand %3.0f: %d Bilder, Mittel %.2f ms, Median %.2f, 95%% %.1f, laengstes %.1f, Schuesse %d, Treffer %d'%(i+1,'Feuer' if fire else 'ohne',side,d,len(dt),np.mean(dt),np.median(dt),np.percentile(dt,95),max(dt),len(s),len(h)),flush=True)
                    if fire:
                        for j in range(len(dt)):
                            q=[j+1-x for x in h if x<=j+1]; D.setdefault(min(min(q),14) if q else 99,[]).append(dt[j])
        for side in (0,1): print('Seite %d:'%side,' '.join('%s %.2f ms'%('Feuer' if k else 'ohne',np.mean([m for q,m in M[k] if q==side])) for k in M))
        a,b=[np.mean([m for q,m in M[k]]) for k in (0,1)]; print('gesamt ohne %.2f ms = %.1f FPS, Treffer %.2f ms = %.1f FPS, Unterschied %+.2f ms'%(a,1000/a,b,1000/b,b-a))
        print('Bilder nach dem Treffer -> Zeit:',' '.join('%d:%.1f(%d)'%(d,np.mean(D[d]),len(D[d])) for d in sorted(D)))
    finally: off(f); send(f,hold.cmd(f,0),10,1); f.quit(); json.dump(X,open('@BO3@/logs/hitw_%s.json'%(C[2] if len(C)>2 else 'x'),'w'))
