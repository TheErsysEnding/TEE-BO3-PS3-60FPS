"""predab.py rounds fire(0/1): the short prediction of version 17 (build/pred_v17.c, loaded live) against the built-in one, changing every 1.5 s in the full crowd
predab.py rounds fire live: the built-in one (alt) against the current pred.c, loaded live (neu)"""
import sys; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from pred import *; import hold,give,crowd
R=int(ARG[0]); fire=ARG[1]=='1'; LV='live' in ARG; f=ftp(); OLDC=P+'pred.c' if LV else '@BO3@/build/pred_v17.c'; install(f,False,OLDC); b,s=code(False,OLDC); E=open('@BO3@/build/patch/zm_all9.elf','rb').read(0xe00000); old=lambda a:struct.unpack_from('>I',E,a-0x10000)[0]
N_='code %x %08x; code %x %08x'%(CALL,old(CALL),COPY,old(COPY)); A_='code %x %08x; code %x %08x'%(CALL,bl(CALL,s['h_pmove']),COPY,bl(COPY,s['h_snap']))
g=give.load(f,'minigun'); A_,N_=(N_,A_) if LV else (A_,N_); V=[(n,crowd.HOME+'; '+w) for n,w in (('alt',A_),('neu',N_))]
def cnt(): return rd(f,(0x2c91300,8),(WORK,8))
send(f,crowd.prep(9)+('scall %x; wait 900; %s'%(g,hold.cmd(f,0x800)) if fire else 'wait 100'),40,1,9.5); x=cnt()
try: abw(f,V,R,1500,250)
finally:
    y=cnt(); print('Serverstaende: eingebaut behalten %d, ganz %d | nachgeladen behalten %d, ganz %d'%(y[0][5]-x[0][5],y[0][6]-x[0][6],y[1][5]-x[1][5],y[1][6]-x[1][6])); print(send(f,hold.cmd(f,0)+'; '+(A_ if LV else N_)+'; where',15,1.5).strip()[-120:-30]); f.quit()
