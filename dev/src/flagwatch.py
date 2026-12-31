"""Does somebody overwrite the stop flag of the streaming (1cac446)?  flagwatch.py [seconds] : reads it all the time, prints every strange value"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *
f=ftp(); t0=time.time(); n=0; bad=[]
while time.time()-t0<(float(A[0]) if A else 40):
    t=send(f,'; '.join(['r32 1cac444 2; wait 33']*60),20,2)
    for a,b in re.findall(r'^01cac444: ([0-9a-f]{8}) ([0-9a-f]{8})',t,re.M):
        n+=1
        if int(a,16)&0xfefefeff: bad.append((round(time.time()-t0,1),a,b))
f.quit(); print(n,'Proben, davon falsch',len(bad),bad[:3])
