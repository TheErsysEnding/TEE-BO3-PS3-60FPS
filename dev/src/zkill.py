"""zkill.py: ends the test with the single zombie: health 1, walk up and shoot; then autorun's round20()"""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from hitwalk import *
f=ftp(); z=[i for i,t,h,hp,p,o in zeds(f) if t==18 and hp>>16]
if len(z)>8: print('die Horde laeuft schon (%d Zombies), nichts getan'%len(z)); f.quit(); sys.exit(0)          # 2026-12-31: round20() found no variables in a match that was already there and quit the game
for k in range(4):
    if not z: break
    S,Q,d=place(f,z[0],1 if k%2==0 else 0); send(f,'w32 %x 00010001; %s; %s; wait 500; %s; wait 1500; %s'%(E+SE*z[0]+540,S,CLIP,hold.cmd(f,0x800),hold.cmd(f,0)),15,1,2); z=[i for i,t,h,hp,p,o in zeds(f) if t==18 and hp>>16]; print('Zombies uebrig',z)
send(f,'w32 25e2190 1000000; w32 25dd4b0 3c',10,1); f.quit()
import autorun; autorun.round20()
