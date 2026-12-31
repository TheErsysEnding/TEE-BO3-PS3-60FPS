"""cmpdump.py pc: registers and local store at the first arrivals at pc, original against one.bin"""
import sys, numpy as np, subprocess, os; sys.path.insert(0,'..')
from prog import *; from lst import image
pc=int(sys.argv[1],16); p=Prog(image('coll'),text_end=0x12b30).analyse(); L=p.livein(pc)
c='cd @BO3_WSL@/build/wf1/spe_phys && P=../r2_waitscene; ./simrun img=$P/spe_nuge_physics.bin,$P/spe_nuge_collision.bin caps=cap/fire_0_coll.bin n=1 q=1 dump=%x:da.bin; timeout 20 ./simrun img=$P/spe_nuge_physics.bin,one.bin caps=cap/fire_0_coll.bin n=1 q=1 dump=%x:db.bin'%(pc,pc)
print(subprocess.run(['wsl','-e','sh','-c',c],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout[:300])
z=2048+0x40000; a=np.fromfile('../da.bin',np.uint8); b=np.fromfile('../db.bin',np.uint8); n=min(len(a),len(b))//z; print('arrivals',len(a)//z,len(b)//z)
for k in range(n):
    x,y=a[k*z:(k+1)*z],b[k*z:(k+1)*z]; rx,ry=x[:2048].view(np.uint32).reshape(128,4),y[:2048].view(np.uint32).reshape(128,4); d=[r for r in range(128) if (rx[r]!=ry[r]).any()]; e=np.nonzero(x[2048:]!=y[2048:])[0]; e=[q for q in sorted(set((e>>4<<4).tolist())) if q!=int(sys.argv[2],16)&0x3fff0]
    print(k,'r1 %x'%rx[1][3],'registers',[(r,'LIVE' if L>>r&1 else '',' '.join('%x'%v for v in rx[r]),' '.join('%x'%v for v in ry[r])) for r in d if L>>r&1],'dead',[r for r in d if not L>>r&1],'LS',['%x'%q for q in e if q<0x22000 or q>=0x3f000][:40])
    if any(L>>r&1 for r in d) or len([q for q in e if q<0x22000]): break
