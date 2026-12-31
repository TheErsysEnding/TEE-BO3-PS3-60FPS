"""trial: the endless loop of the job helper without lowering its priority (word 2c98ae0 = 3), and more tries at a lock before the nap (word at 6296b8). Loads prio_b2 at dcec40 and points 1875c to it"""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from abw import *; import cload,ldfile
b,s=cload.build(['@BO3@/build/leaf/prio2.S'],0xdcec40,(),'prio2'); f=ftp(); print(ldfile.load(f,[(0xdcec40,b)]).strip()[-40:]); print(send(f,'code 1875c %08x; w32 2c98ae0 3; wait 1500; where; r32 1875c 1; r32 6296b8 1'%(bl(0x1875c,s['prio_b2'])&~1),15,1.5).strip()[-220:]); f.quit()
