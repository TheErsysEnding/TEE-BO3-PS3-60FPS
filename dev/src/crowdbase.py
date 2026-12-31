"""crowdbase.py [rounds]: the fixed crowd without and with fire of the Death Machine in turns: time per picture over 3 s each, and the number of living zombies near the player (entity table, health > 0)"""
import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import hold,give,crowd
f=ftp(); g=give.load(f,'minigun'); R={0:[],1:[]}
try:
    for i in range(int(A[0]) if A else 4):
        for fire in (0,1):
            a=send(f,crowd.prep(9)+'scall %x; wait 900; %s; wait 100; '%(g,crowd.HOME)+(hold.cmd(f,0x800)+'; ' if fire else '')+'mark a; wait 3000; mark b; '+hold.cmd(f,0)+'; where',40,1,14)
            (n0,t0),(n1,t1)=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; R[fire].append((t1-t0)/(n1-n0)); print('%d %-10s %.1f ms = %.1f FPS'%(i+1,'mit Feuer' if fire else 'ohne',R[fire][-1],1000/R[fire][-1]),flush=True)
finally: send(f,hold.cmd(f,0),10,1); f.quit()
for k in R: m=sum(R[k])/len(R[k]); print('%-10s Mittel %.1f ms = %.1f FPS'%('mit Feuer' if k else 'ohne',m,1000/m))
