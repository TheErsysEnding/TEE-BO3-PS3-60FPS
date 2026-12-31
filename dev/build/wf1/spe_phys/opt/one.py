"""one.py head: collision program with one trace only -> one.bin; then the transfers of both runs are compared"""
import sys, subprocess, os; sys.path.insert(0,'..')
from spuopt import *; from lst import image
p=Prog(image('coll'),text_end=0x12b30).analyse(); path=np.fromfile('../path_coll.bin',np.uint16); rom=(0x12b30,0x13230)
s=sel.choose(p,path,maxlen=400,keep=0.35,dens=20); h=int(sys.argv[1],16); t=[t for t in s.T if t.head==h][0]; r=compile_trace(p,t,rom); W,head=link(p,[r],0x22000); open('../one.bin','wb').write(patch(p,W,head,0x22000))
c='cd @BO3_WSL@/build/wf1/spe_phys && P=../r2_waitscene; ./simrun img=$P/spe_nuge_physics.bin,$P/spe_nuge_collision.bin caps=cap/fire_0_coll.bin n=1 q=1 log=la.bin; timeout 20 ./simrun img=$P/spe_nuge_physics.bin,one.bin caps=cap/fire_0_coll.bin n=1 q=1 log=lb.bin'
print(subprocess.run(['wsl','-e','sh','-c',c],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout[:500])
a=np.fromfile('../la.bin',np.uint32).reshape(-1,8); b=np.fromfile('../lb.bin',np.uint32).reshape(-1,8); print(len(a),len(b)); n=min(len(a),len(b)); d=np.nonzero((a[:n,1:5]!=b[:n,1:5]).any(1))[0]
if len(d):
    k=d[0]
    for q in range(max(0,k-3),k+2): print(q,' '.join('%x'%x for x in a[q]),' | ',' '.join('%x'%x for x in b[q]))
for k,w in enumerate(W): print('%x %-34s'%(0x22000+4*k,text(dec(w),0x22000+4*k)),end='' if k&3!=3 else '\n')
