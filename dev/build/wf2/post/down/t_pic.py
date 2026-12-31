"""t_pic.py: what is left of the rare differences of one step (t_num.py) in the finished picture: the simulator calculates the rest of the post-processing (draws 2 to 14 of step 45) with the 320 x 180 picture of the game's two passes and with ours; compares the finished picture (f80000 and the enlarged one)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys, subprocess, glob
from t_num import *
H='@BO3@/build/wf2/post/sim/'
def pictures(k):
    S=np.fromfile(H+'dn%d/s41_00f80000_960x720_cA.raw'%k,np.uint8).reshape(720,960,4).astype(np.int32); J,I=np.mgrid[0:180,0:320]; x=((I.ravel()+.5)/320); y=((J.ravel()+.5)/180); n=len(x); P=Pic(S,True); o={}
    jj,ii=np.mgrid[0:360,0:320]; c=np.stack([(ii.ravel()+.5)/320-1e-8,(jj.ravel()+.5)/360-1e-7]); first=np.floor(P(c).astype(np.float64)*255+.5).astype(int).T.reshape(360,320,4); o['game']=(129*first[0::2]+127*first[1::2]+128)>>8
    for nm,Q in (('A',PA),('B',PB)): inp=np.zeros((n,4),f32); inp[:,0]=x.astype(f32); inp[:,1]=y.astype(f32); o[nm]=np.floor(run(Q,{T0:inp},Pic(S,False),n,0).astype(np.float64)*255+.5).astype(int).T.reshape(180,320,4)
    z=np.zeros((720,1024,4),np.uint8); z[:,:960]=S; z.tofile(H+'dn%d/scene.raw'%k)
    for nm,v in o.items(): b=np.zeros((180,640,4),np.uint8); b[:,:320]=v; b.tofile(H+'dn%d/s610_%s.raw'%(k,nm))
    return o
if __name__=='__main__':
    L=['cd @BO3_WSL@/build/wf2/post/sim']
    for k in (2,3):
        pictures(k)
        for nm in ('game','A','B'): L.append('mkdir -p dn%d/o_%s; ./rsxsim ../../../../logs/snap/frame%d/frame.cmd -t 4 -steps 45 -skip 45:0-1 -both -mem c0f80000=dn%d/scene.raw -mem c0610000=dn%d/s610_%s.raw -dump 45 -o dn%d/o_%s 2>&1 | tail -1 | cut -c1-200'%(k,nm,k,k,k,nm,k,nm))
    open(H+'p/pic.sh','w',newline='\n').write('\n'.join(L)+'\n'); print(subprocess.run(['wsl','-e','sh','@BO3_WSL@/build/wf2/post/sim/p/pic.sh'],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'),encoding='utf8',errors='replace').stdout[-900:])
    for k in (2,3):
        fs=sorted(os.path.basename(x) for x in glob.glob(H+'dn%d/o_game/*B.raw'%k))
        for nm in ('A','B'):
            for f_ in fs:
                a,b=[np.fromfile(H+'dn%d/o_%s/%s'%(k,q,f_),np.uint8) for q in ('game',nm)]
                if '_c' not in f_: continue
                d=np.abs(a.astype(int)-b.astype(int)).reshape(-1,4)[:,1:].max(1); print('frame%d form %s %-34s pixels %7d different %6d, by more than 1: %d, largest %d'%(k,nm,f_,len(d),(d>0).sum(),(d>1).sum(),d.max()))
