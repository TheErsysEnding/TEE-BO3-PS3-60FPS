"""simglow.py [frame2|frame3] [partdir] : the machine code of the part (glow.bin) works on the RECORDED command words of the picture; the words it makes go through the chip simulator.
The simulator draws one target per draw, so the extra pass is drawn twice for it: high part (our program) into the first target, low part (the same program with the other result) into the second.
Then the finished pictures (colour correction 9c0000, edge smoothing f80000) are compared with the ones of the unchanged stream."""
import sys,os,struct,subprocess; ARG=sys.argv[1:]; os.environ['OPENBLAS_NUM_THREADS']='1'
rec=next((a for a in ARG if a.startswith('frame')),'frame2'); os.environ['PARTDIR']=next((a for a in ARG if '/' in a),'@BO3@/build/wf2/attack_rep/post2/'); sys.argv=['x']
sys.path[:0]=['@BO3@/build/wf2/attack_rep/post2','@BO3@/build/wf2/post','@BO3@/build/wf2/mem']
import numpy as np, t_glow as G; from t_glow import m,c,wk,J,sym,T
from frame import Mem,walk,starts
F=Mem(rec); S=[]; n=0; A=B=None
for a,k,v in walk(F,starts(F)[0]):
    if not isinstance(k,int): continue
    S.append((a,k,v))
# places in the stream: behind the last glow pass (target 64c000, texture 610000) and behind the colour correction (texture 64c000 and 2e50000)
R={}; first=None; ends=[]; st=None
for a,k,v in S:
    me=k&0xfffc
    if me==0x1fd8: st=a
    if me==0x1808 and v[0]: hit=(R.get(0x210),R.get(0x1a00),R.get(0x1a20))
    if me==0x1808 and not v[0] and hit:
        if hit[0]==0x64c000 and hit[1]==0x610000: A0,A1=st,a+8
        if hit[1]==0x64c000 and hit[2]==0x2e50000: A2=a+8; break
    for i,x in enumerate(v): R[me if k&0x10000 else me+4*i]=x
assert A0>>14==A2>>14 or (A0-0x30001200)>>14==(A2-0x30001200)>>14,(hex(A0),hex(A2)); print(rec,'words of the game %x..%x..%x'%(A0,A1,A2))
W=lambda a,b:F.b(a,b-a)
for x,o,nn in J['parts']['glow']['places']: x=int(x,16); m.w32(x,0x48000001|(sym[nn.split()[1]]-x)&0x3fffffc)
m.write(wk,bytes(128)); BUF=0x30100000; lead=0x400                                    # the words in front stand in front of the buffer's place too (search backwards)
def go():
    h=W(A0-lead,A1); m.write(BUF,h); m.w32(c,BUF,BUF+0x10000,BUF+len(h)); r=m.call(sym['glow_split']); assert not r.abi,r.abi; p=m.r32(c+8); h=W(A1,A2); m.write(p,h); m.w32(c+8,p+len(h)); r=m.call(sym['glow_apply']); assert not r.abi
    e=m.r32(c+8); return m.read(BUF+lead,e-BUF-lead),m.r32(wk,9)
go(); new,w=go(); print('work words',w,'words',(A2-A0)//4,'->',len(new)//4); assert w[2]==2,'the part has not drawn'
L=G.cmds(new); prog=m.read(T,896); low=open('@BO3@/build/wf2/attack_rep/sim/low2.fp','rb').read(); old=os.environ['PARTDIR'].endswith('post/part/')
if old:
    import glowp; low=G.asm(glowp.SPLIT.replace('MUL.X H0.xyz, R1, {0.00392156862745098}.x','MOV.X H0.xyz, H4'))
prog=prog[:0x280]+low+prog[0x280+len(low):]; o=b''; i=0; done=0
pk=lambda h,v:struct.pack('>%dI'%(1+len(v)),h,*v)
while i<len(L):
    h,v=L[i]
    if h==0x40220 and v==(0x13,): o+=pk(h,(1,)); done=1; i+=1; continue
    if done==1 and h==0x41808 and v[0]:
        q=b''
        while 1:
            q+=pk(*L[i]); i+=1
            if L[i-1][0]==0x41808 and L[i-1][1]==(0,): break
        o+=q+pk(0x40220,(2,))+pk(0x408e4,((T+0x280)&0xfffffff|1,))+q; done=2; continue
    o+=pk(h,v); i+=1
assert done==2; D='@BO3@/build/wf2/attack_rep/sim/pk/'; os.makedirs(D,exist_ok=True); [os.remove(D+f) for f in os.listdir(D)]
open(D+'stream.bin','wb').write(o+struct.pack('>I',0x20000000|A2-0x30000000)); open(D+'jump.bin','wb').write(struct.pack('>I',0x20000000|0xe000000)); open(D+'prog.bin','wb').write(prog)
m.close(); cmd='cd @BO3_WSL@/build/wf2/attack_rep/sim && ./pokesim ../../../../logs/snap/%s/frame.cmd -until 45 -poke %x=pk/jump.bin 3e000000=pk/stream.bin %x=pk/prog.bin -dump 45 -o pk -t 3 2>&1 | tail -3'%(rec,A0,T)
env=dict(os.environ,MSYS_NO_PATHCONV='1'); print(subprocess.run(['wsl','-e','sh','-c',cmd],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=env).stdout[-300:])
ref='@BO3@/build/wf2/attack_rep/sim/%s/'%{'frame2':'o2','frame3':'o3'}[rec]; P=lambda d,f:np.fromfile(d+f,np.uint8).reshape(720,960,4)[...,1:].astype(int)
f2=lambda d,f:np.fromfile(d+f,'>f2').reshape(90,160,4).astype(np.float64)[...,:3]; g=f2(ref,'s45_0064c000_160x90_fA.raw'); g2=f2(D,'s45_0064c000_160x90_fA.raw'); print('half float glow itself unchanged:',(g==g2).all(),'largest value %.3f'%g.max())
import re
def pic8(off):
    f=next(f for f in os.listdir(D) if f.startswith('s45_%s_'%off) and f.endswith('_cA.raw')); w,h=map(int,re.search(r'_(\d+)x(\d+)_c',f).groups()); return np.fromfile(D+f,np.uint8).reshape(h,w,4)[:90,:160,1:].astype(np.float64)
hi,lo=pic8('00610000'),pic8('00610280'); s=(hi+lo/255)*4/255; print('sum of both parts against the half float glow: largest difference %.6f (one step of the low part %.6f)'%(np.abs(s-g).max(),4/255/255))
for f,t in (('s45_009c0000_960x720_cA.raw','colour correction'),('s45_00f80000_960x720_cA.raw','finished 3D picture (edge smoothing)')):
    d=np.abs(P(ref,f)-P(D,f)).max(2); print('%-38s changed %6d of 691200 (%.2f %%), > 1: %d, > 2: %d, > 4: %d, largest %d'%(t,(d>0).sum(),100*(d>0).mean(),(d>1).sum(),(d>2).sum(),(d>4).sum(),d.max()))
