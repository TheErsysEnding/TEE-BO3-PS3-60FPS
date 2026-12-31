"""free movement with the short prediction (map without zombies): path with the original calculation and with the short one, same inputs, compare where the player ends and how often the short way held"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from abw import *
W=int(A[0],16) if A else 0x2c91300; HOME='tp 857 -5331 128 0 0'
S=[('geradeaus','pad 1500 0 128 0 128 128'),('zurueck','pad 1500 0 128 255 128 128'),('links','pad 1000 0 0 128 128 128'),('rechts','pad 1000 0 255 128 128 128'),('drehen','pad 1200 0 128 128 200 128'),('laufen+drehen','pad 2000 0 128 0 176 128'),
 ('sprinten','pad 200 0 128 0 128 128; pad 1800 4 128 0 128 128'),('springen','pad 200 4000 128 128 128 128; wait 900'),('laufen+springen','pad 300 0 128 0 128 128; pad 200 4000 128 0 128 128; pad 1000 0 128 0 128 128'),
 ('ducken+laufen','pad 150 2000 128 128 128 128; wait 300; pad 1500 0 128 0 128 128; pad 200 4000 128 128 128 128; wait 500'),('schiessen+laufen','pad 1500 800 128 0 128 128'),('zielen+laufen','pad 1500 400 128 0 128 128'),('rutschen','pad 200 0 128 0 128 128; pad 700 4 128 0 128 128; pad 700 2000 128 0 128 128; pad 200 4000 128 128 128 128')]
f=ftp()
def run(name,cmd,off):
    c='w32 %x %d; %s; wait 500; r32 %x 8; where; %s; wait 700; where; r32 %x 8'%(W,off,HOME,W,cmd,W)
    a=send(f,c,30,3); P=re.findall(r'pos (-?\d+) (-?\d+) (-?\d+) ang (-?\d+) (-?\d+)',a); Z=[[int(x,16) for x in m[1].split()] for m in re.finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',a,re.M)]
    return P,Z
for name,cmd in S:
    o=run(name,cmd,1); n=run(name,cmd,0); z=n[1]
    print('%-18s Original endet %-24s neu %-24s kurz %d ganz %d'%(name,' '.join(o[0][-1]) if o[0] else '?',' '.join(n[0][-1]) if n[0] else '?',z[-1][5]-z[0][5] if len(z)>1 else -1,z[-1][6]-z[0][6] if len(z)>1 else -1))
f.quit()
