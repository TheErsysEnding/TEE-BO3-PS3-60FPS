"""snapfire.py name fire(0/1) [addr len ...]: all commands of one picture (cmdscan.py) in the fixed crowd, with or without constant fire of the Death Machine"""
import sys,time; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import hold,give,crowd
R=A[2:] or '30000000 100000 38000000 700000 cdfa0000 148000 ce3a0000 148000 c31c0000 40000 c2f40000 40000'.split()
f=ftp(); g=give.load(f,'minigun')
a=send(f,crowd.prep(9)+'scall %x; wait 900; %s; gpu 1; '%(g,crowd.HOME)+(hold.cmd(f,0x800)+'; ' if A[1]=='1' else '')+'wait 1500; snap '+' '.join(R)+'; '+hold.cmd(f,0)+'; gpu 0; where',60,2,13); print(a.strip()[-300:])
time.sleep(1); d=get(f,T+'tee_dump.bin'); open('@BO3@/logs/zm6/%s.cmd'%A[0],'wb').write(d); print(len(d),'Byte'); f.quit()
