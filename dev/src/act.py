"""act.py [rounds] [secs]: pictures per second in round 20 for standing, shooting, walking and turning (light build), in changing order; prints the switch word tests if given
   act.py rounds "off words" "on words"  compares two states within each action"""
import sys,re; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import phases
R=int(A[0]) if A else 3
ACT=[('stehen','wait 8000'),('schiessen','pad 100 0800; wait 700; '*10),('laufen','pad 2000 0 128 0; pad 2000 0 128 255; pad 2000 0 0 128; pad 2000 0 255 128'),('drehen','pad 8000 0 128 128 190 128')]
f=ftp(); D={}
def one(c,pre=''):
    a=send(f,'%s%s; wait 1000; mark a; %s; mark b'%(pre and pre+'; ',phases.HOME,c.rstrip('; ')),60,9); M=[(int(m[1]),int(m[2])) for m in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; return (M[1][1]-M[0][1])/(M[1][0]-M[0][0])
V=[('',''),] if len(A)<3 else [('A',A[1]),('B',A[2])]
for r in range(R):
    for n,c in (ACT if r%2==0 else ACT[::-1]):
        for v,w in (V if r%2==0 else V[::-1]): D.setdefault((n,v),[]).append(one(c,w))
for v,w in V: print(v or 'FPS','  '.join('%s %.1f'%(n,1000/(sum(D[n,v])/len(D[n,v]))) for n,_ in ACT),'  einzeln',' | '.join(' '.join('%.1f'%(1000/x) for x in D[n,v]) for n,_ in ACT))
f.quit()
