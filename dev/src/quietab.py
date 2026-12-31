"""quietab.py rounds fire(0/1) base=command,command name=command,command ...: the single-zombie scene without teleporting between the windows, first at the left, then at the right place; variants change every 1.3 s, the first one is the base and is put back at the end"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from abw import *; import hold,math
R=int(ARG[0]); fire=ARG[1]=='1'; V=[(a.split('=',1)[0],a.split('=',1)[1].replace(',','; ') or 'wait 1') for a in ARG[2:]]; f=ftp(); PL=((857,-5331,0),(1400,-5335,180)); D={}
try:
    for x,y,yaw in PL:
        send(f,'tp %d %d 128 2 %d; wait 700; %s'%(x,y,yaw,hold.cmd(f,0x800 if fire else 0)),15,1,1); W=[(n,'tp %d %d 128 2 %d; '%(x,y,yaw)+w) for n,w in V]; print('Platz %d'%x); q=abw(f,W,R,1100,200)
        for n in q: D.setdefault(n,[]).extend(q[n])
finally: print(send(f,hold.cmd(f,0)+'; '+V[0][1]+'; where',15,1.5).strip()[-150:-30]); f.quit()
b=V[0][0]
for n,_ in V[1:]:
    d=[x-y for x,y in zip(D[n],D[b])]; e=sum(d)/len(d); s=math.sqrt(sum((x-e)**2 for x in d)/max(1,len(d)-1)/len(d)); print('zusammen %-12s %+.2f +- %.2f ms'%(n,e,s))
