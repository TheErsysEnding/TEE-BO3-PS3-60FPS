import sys; sys.path.insert(0,'@BO3@/build/wf2/sim/near/v4'); from h4 import *
O4='@BO3_WSL@/build/wf2/attack_order4/'; R='@BO3@/build/wf2/sim/near/v4/run/'
def go_(scene,lst,old,new,runs,*opt):
    r=subprocess.run(['wsl','-e','sh','-c','cd %s && timeout 250 @BO3_WSL@/build/wf2/attack_models_b/lit2/spe %s.txt lit %s 0 %s %s %sbin/ilists_d3ec80.bin@d3ec80 %s %s 2>&1'%(W(R),scene,lst,old,new,O4,runs,' '.join(opt))],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); return r.stdout
if __name__=='__main__':
    A=sys.argv[1:]; B=O4+'bin/%s.bin'; print(go_(A[0],A[1],B%A[2],B%A[3],A[4],*A[5:])[:6000])
