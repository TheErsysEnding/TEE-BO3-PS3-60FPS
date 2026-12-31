"""logrun.py snap job kind which 'grep pattern' [n]: transfers of a run"""
import sys; A=sys.argv[1:]; sys.argv=['x']
from jobrun import *
import msim as ms
m=Mem(A[0]); r0=ms.run
def run(prog,regs,s,name,env):
    r=subprocess.run(['wsl','-e','sh','-c',"cd %s && LOG=1 /tmp/models2_%s %s.reg %s.scr %s.out | grep -n '%s' | head -%s"%(ms.W(H+'spu/'),prog,name,name,name,A[4],A[5] if len(A)>5 else '30')],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); print(r.stdout[-6000:]); return [],'',1
ms.run=run
try: job(m,A[1],int(A[2]),A[3])
except SystemExit as e: pass
