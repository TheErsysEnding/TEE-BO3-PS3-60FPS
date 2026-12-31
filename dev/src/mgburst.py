"""Profile of the first moment in which the Death Machine hits the full crowd, several times:  mgburst.py name [times] [ms] [us] [pause s] [fire 0/1] [delay ms after the first shot]   (fixed place and endless zombies from crowd.py)"""
import sys,re,time,json,os; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import proftake as PT,hold,give,crowd
name=A[0]; N=int(A[1]) if len(A)>1 else 3; ms=int(A[2]) if len(A)>2 else 1500; us=int(A[3]) if len(A)>3 else 500; pause=float(A[4]) if len(A)>4 else 8; fire=A[5]!='0' if len(A)>5 else True; delay=int(A[6]) if len(A)>6 else 100
f=ftp(); g=give.load(f,'minigun'); h=hold.cmd(f,0x800)
P=PT.known(f)
d=b''; fr=tm=0
for i in range(N):
    a=send(f,crowd.prep(pause)+'scall %x; wait 900; %s; %smark prof; prof %d %d ef0 0 f00 %s; mark ende; %s; where'%(g,crowd.HOME,(h+'; wait %d; '%delay) if fire else '',ms,us,' '.join('%x'%b for n,b in P),hold.cmd(f,0)),ms/1000+pause+26,ms/1000+pause+1+delay/1000)
    assert 'samples, words' in a, 'keine Stichproben: '+a[-300:]; m=re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)',a,re.S); n0,t0,n1,t1=map(int,m.groups()); fr+=n1-n0; tm+=t1-t0; x=get(f,'/dev_hdd0/tmp/tee_dump.bin'); r=4*(4+26*len(P)); x=x[:len(x)//r*r]; d+=x; print('Lauf %d: %.1f ms = %.1f FPS, %d Proben, %s'%(i+1,(t1-t0)/(n1-n0),1000*(n1-n0)/(t1-t0),len(x)//r,re.search(r'client .*',a)[0][:62]),flush=True)
f.quit(); open(PT.D+name+'.prf','wb').write(d); json.dump(dict(threads=[n for n,b in P],frame_ms=tm/fr,words=26,build=os.environ.get('BUILD','bo3zm18m')),open(PT.D+name+'.prj','w')); print('zusammen %.2f ms = %.1f FPS'%(tm/fr,1000*fr/tm))
