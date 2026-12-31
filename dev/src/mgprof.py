"""Sampling profile while the Death Machine fires into the crowd:  mgprof.py name [ms] [us] [0 = without shooting]"""
import sys,re,time,json,os; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import proftake as PT,hold,give
name=A[0]; ms=int(A[1]) if len(A)>1 else 6000; us=int(A[2]) if len(A)>2 else 900; fire=A[3]!='0' if len(A)>3 else True
f=ftp(); KF='@BO3@/build/threads_%s.json'%IP.replace('.','_'); g=give.load(f,'minigun'); h=hold.cmd(f,0x800)
pr,T=PT.threads(f); P,bad=PT.pick(T); print(P,'nicht eindeutig:',bad)
body='scall %x; wait 1200; %smark prof; prof %d %d ef0 0 f00 %s; mark ende; %s; where'%(g,(h+'; wait 400; ') if fire else '',ms,us,' '.join('%x'%b for n,b in P),hold.cmd(f,0))
a=send(f,body,ms/1000+25,ms/1000+3); print(a.strip()[-330:]); m=re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)',a,re.S); n0,t0,n1,t1=map(int,m.groups()); fm=(t1-t0)/max(1,n1-n0); time.sleep(.5)
d=get(f,'/dev_hdd0/tmp/tee_dump.bin'); f.quit(); open(PT.D+name+'.prf','wb').write(d); json.dump(dict(threads=[n for n,b in P],frame_ms=fm,words=26,build=os.environ.get('BUILD','bo3zm16l')),open(PT.D+name+'.prj','w')); print('%d Byte, Bild %.2f ms = %.1f FPS'%(len(d),fm,1000/fm))
