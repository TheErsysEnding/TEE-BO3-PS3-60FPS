"""One single zombie: what does a hit cost?  onehit.py weapon <name> | base <rounds> [s] | one | zed | hp <index>
weapon: give a weapon   base: alternately without and with fire (same view)   one: lets exactly one zombie in   zed: lists the living zombies   hp: gives this zombie 32000 health"""
import sys,re,struct,time,json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send,picture; from ps3 import *; import hold,give,crowd
E,NE,SE=0x17bb2e8,1200,848; CLIP='w32 18c4868 %x'%0x1f4      # rounds in the magazine of the weapon in the first slot, server side
def pics(a):
    M=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark a n=(\d+) t=(\d+)',a)]; L=[]; n0,t0=M[0]
    for n1,t1 in M[1:]:
        if n1>n0: L+=[(t1-t0)/(n1-n0)]*(n1-n0); n0,t0=n1,t1
    return L
def zeds(f):
    a=send(f,'dump %x %x'%(E,NE*SE),40); time.sleep(1); d=get(f,T+'tee_dump.bin'); R=[]
    for i in range(NE):
        o=d[i*SE:i*SE+SE]
        if o[467]>>6&1: R.append((i,o[359],o[506],struct.unpack('>I',o[540:544])[0],struct.unpack('>3f',o[432:444]),o))
    return R
def spot(f,z):
    """command text that turns the player towards the zombie z, from where both stand now"""
    import math
    a=send(f,'r32 %x 3; r32 %x 3'%(E+432,E+SE*z+432),10,1); P=[[struct.unpack('>f',bytes.fromhex(x))[0] for x in m.split()] for m in re.findall(r'^[0-9a-f]{8}: ((?:[0-9a-f]{8} ?){3})',a,re.M)]
    dx,dy=P[1][0]-P[0][0],P[1][1]-P[0][1]; return 'tp %.0f %.0f %.0f 8 %.0f'%(P[0][0],P[0][1],P[0][2]+1,math.degrees(math.atan2(dy,dx))),math.hypot(dx,dy)
def one(f,tries=3):
    """number of the single living zombie with full health again; lets exactly one in if there is none"""
    import gscvar; V=gscvar.Vars('auto'); v={n:[x for x in V.named(n) if x['type']==7][0]['addr'] for n in('zombie_total','zombie_health')}
    for k in range(tries):
        z=[i for i,t,h,hp,p,o in zeds(f) if t==18 and hp>>16]
        if len(z)==1: send(f,'w32 %x 7fff7fff; %s; wait 1500'%(E+SE*z[0]+540,crowd.HOME),15,1,1.5); return z[0]
        if z: sys.exit('mehr als ein Zombie: %s'%z)
        send(f,'w32 %x 7fff; w32 %x 1; dvar 19083c4 0; %s; wait 17000; dvar 19083c4 1; %s'%(v['zombie_health'],v['zombie_total'],crowd.HOME,crowd.HOME),40,2,17)
    sys.exit('kein Zombie gekommen')
if __name__=='__main__':
    f=ftp()
    if A[0]=='weapon': g=give.load(f,A[1]); print(send(f,'scall %x; wait 1500; shot; where'%g,20,3).strip()[-200:]); time.sleep(1); print(picture(f,'waffe_'+A[1]))
    if A[0]=='zed':
        for i,t,h,hp,p,o in zeds(f):
            if hp or t in(1,17,15,16): print('Objekt %4d Typ %2d Handler %2d Gesundheit %08x Ort %d %d %d'%(i,t,h,hp,*p))
    if A[0]=='base':
        n=int(A[1]); s=float(A[2]) if len(A)>2 else 2.; R={0:[],1:[]}
        for i in range(n):
            for fire in ((0,1) if i%2==0 else (1,0)):
                a=send(f,'%s; %s; '%(crowd.HOME,CLIP)+(hold.cmd(f,0x800)+'; ' if fire else '')+'wait 400; mark a; wait %d; mark b; '%(s*1000)+hold.cmd(f,0)+'; wait 500; where',30,1,s+1)
                (n0,t0),(n1,t1)=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; R[fire].append((t1-t0)/(n1-n0)); print('%d %-10s %.2f ms = %.1f FPS  %s'%(i+1,'Feuer' if fire else 'ohne',R[fire][-1],1000/R[fire][-1],re.search(r'ang .*?t',a)[0][:40]),flush=True)
        for k in R: m=sum(R[k])/len(R[k]); print('%-6s Mittel %.2f ms = %.1f FPS'%('Feuer' if k else 'ohne',m,1000/m))
    f.quit()
