"""lists.py: common part: rain draws of a recorded picture, writing of list files, start of the simulator with other index lists in run B"""
import sys, struct, subprocess, os; sys.path[:0]=['@BO3@/build/wf2/vp','@BO3@/build/wf2/fx/pc']
from rain2 import *
SIM='@BO3@/build/wf2/fx/pc/sim/'
def rain(name):
    """[(number of the draw in its step, Draw, constants, positions, numbers)]"""
    m=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%name); cnt={}; O=[]
    for d in frame(m,consts=True,allstate=True):
        k=cnt.get(d.step,0); cnt[d.step]=k+1
        if d.vp==0x3301cab0: C,pos,tc,ix=quads(m,d); O.append((d.step,k,d,C,pos,ix))
    return m,O
def write(fn,L):
    """L = [(step, number, numbers the game has, new numbers)]"""
    with open(fn,'wb') as f:
        f.write(struct.pack('<I',len(L)))
        for s,k,n0,ix in L: f.write(struct.pack('<4I',s,k,n0,len(ix))+np.asarray(ix,'<u4').tobytes())
def sim(name,fn,*opt):
    r=subprocess.run(['wsl','-e','sh','-c','cd @BO3_WSL@/build/wf2/fx/pc/sim && ./rsxsim_l ../../../../../logs/snap/%s/frame.cmd -t 3 -lists %s %s'%(name,fn,' '.join(opt))],stdin=subprocess.DEVNULL,capture_output=True,env={**os.environ,'MSYS_NO_PATHCONV':'1'}); return r.stdout.decode('latin1')+r.stderr.decode('latin1')
