"""Which of my trial parts makes somebody overwrite the stop flag of the streaming?  flagtest.py [parts ...] : each part on and off while the player turns around, then the flag is read"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *; import new17,scantest,roomtest,ldfile
B,H=new17.make(); f=ftp(); send(f,new17.words(H,()),20,2); time.sleep(.5); ldfile.load(f,[(scantest.W,bytes(64)),(roomtest.WORK,bytes(128))]+B)
for p in (A or ['nichts','tex','srv','room','tmp','scan','upd']):
    on=new17.words(H,() if p=='nichts' else p.split('+')); off=new17.words(H,())
    t=send(f,'; '.join(['%s; pad 1500 0 128 128 200 128; %s; pad 300 0800'%(on,off)]*3+['wait 200; r32 1cac444 2; r32 1c3fe08 1; r32 1c40a30 1; r32 2c98900 2']),30,7)
    v=dict(re.findall(r'^(0[0-9a-f]{7}): ([0-9a-f ]*)$',t,re.M)); w=int(v['01cac444'].split()[0],16); bad=bool(w&0xfefefeff); print(time.strftime('%H:%M:%S'),'%-8s'%p,v,'<<< UEBERSCHRIEBEN' if bad else 'in Ordnung')
    if bad: send(f,'w32 1cac444 0',10,1)
f.quit()
