"""bench.py name [rounds per block] [clocks]: pictures per second in round 20 for standing, shooting, walking, looking around; the clocks take turns in the same match (default 500,700,700,500).
The same way for every version, so that the numbers can be compared.  Result also in logs/bench/name.json"""
import sys,re,json,os,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import phases, autorun as AR
N=A[0]; R=int(A[1]) if len(A)>1 else 2; K=(A[2] if len(A)>2 else '500,700,700,500').split(',')
ACT=[('stehen','wait 8000'),('schiessen','pad 100 0800; wait 700; '*10),('laufen','pad 2000 0 128 0; pad 2000 0 128 255; pad 2000 0 0 128; pad 2000 0 255 128'),('umsehen','pad 8000 0 128 128 190 128')]
def one(f,c):
    for v in range(3):
        a=send(f,'%s; wait 1000; mark a; %s; mark b; where'%(phases.HOME,c.rstrip('; ')),60,10); M=[(int(m[1]),int(m[2])) for m in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; h=re.search(r'health (\S+)',a)
        if len(M)==2: break
        time.sleep(3)
    if not h or h[1].startswith('0000'): print('Spielfigur tot oder Match zu Ende, abgebrochen',a[-200:]); sys.exit(1)
    return (M[1][1]-M[0][1])/(M[1][0]-M[0][0])
D={}; n=0
for k in K:
    c=AR.clock(k); f=ftp(); send(f,'wait 2500',20,3)
    for r in range(R):
        for name,cmd in (ACT if n%2==0 else ACT[::-1]): D.setdefault(k,{}).setdefault(name,[]).append(one(f,cmd))
        n+=1
    f.quit(); print(time.strftime('%H:%M:%S'),'Takt',c,'  '.join('%s %s'%(x,' '.join('%.1f'%(1000/v) for v in D[k][x][-R:])) for x,_ in ACT))
os.makedirs('@BO3@/logs/bench',exist_ok=True); json.dump(D,open('@BO3@/logs/bench/%s.json'%N,'w',newline='\n'),indent=1)
for k in sorted(D): print(N,k,'  '.join('%s %.1f'%(x,1000*len(D[k][x])/sum(D[k][x])) for x,_ in ACT),'  gesamt %.1f'%(1000*sum(len(v) for v in D[k].values())/sum(sum(v) for v in D[k].values())))
