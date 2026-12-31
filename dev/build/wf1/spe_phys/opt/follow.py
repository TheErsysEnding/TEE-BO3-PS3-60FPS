"""follow.py: where the run with one.bin leaves the way of the original; prints the last ways out of the new code before"""
import sys, numpy as np, subprocess, os; sys.path.insert(0,'..')
from prog import *; from lst import image
c='cd @BO3_WSL@/build/wf1/spe_phys && P=../r2_waitscene; timeout 20 ./simrun img=$P/spe_nuge_physics.bin,one.bin caps=cap/fire_0_coll.bin n=1 q=1 path=pone.bin'
subprocess.run(['wsl','-e','sh','-c',c],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
a=np.fromfile('../path_coll.bin',np.uint16).astype(int)*4
if not os.path.exists('../pone.bin'): print('no path (the run stopped)'); raise SystemExit
b=np.fromfile('../pone.bin',np.uint16).astype(int)*4; print(len(a),len(b)); i=j=0; last=[]
while i<len(a) and j<len(b):
    if b[j]>=0x22000:
        k=j
        while k<len(b) and b[k]>=0x22000: k+=1
        x=b[k] if k<len(b) else None; q=i
        while q<len(a) and not (a[q]==x and (a[q:q+6]==b[k:k+6]).all()): q+=1
        last.append((hex(b[j]),hex(b[k-1]),hex(x) if x else None,q-i)); j=k; i=q; continue
    if a[i]!=b[j]: print('different at',i,j,hex(a[i]),hex(b[j]),'last ways out',last[-4:]); break
    i+=1; j+=1
print(i,j)
