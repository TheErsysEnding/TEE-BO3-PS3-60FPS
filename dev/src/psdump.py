import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from pred import *; import hold,give,crowd
f=ftp(); g=give.load(f,'minigun'); ps=0x18c42e8; D=[]
send(f,crowd.prep(6)+'scall %x; wait 900'%g,30,1,7)
for k in range(3):
    if k==1: send(f,hold.cmd(f,0x800)+'; wait 1500',10,1,1.5)
    if k==2: send(f,hold.cmd(f,0)+'; wait 1500',10,1,1.5)
    send(f,'dump %x 2e80'%ps,15,1); time.sleep(.6); D.append(get(f,T+'tee_dump.bin')[:0x2e80]); print(len(D[-1]))
f.quit()
import pickle; pickle.dump(D,open('@BO3@/logs/ps3.pkl','wb'))
W=[struct.unpack('>%dI'%(len(d)//4),d) for d in D]; fl=lambda x: struct.unpack('>f',struct.pack('>I',x))[0]
sh=lambda x: '%d'%x if x<100000 else ('%.4g'%fl(x) if 1e-6<abs(fl(x))<1e7 else '%08x'%x)
for i in range(700//4,1300//4):
    v=[w[i] for w in W]
    if any(v): print(4*i,[sh(x) for x in v],'*' if len(set(v))>1 else '')
