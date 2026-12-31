"""prof.py name file: cycles per function of the added code out of PROF of sim2"""
import sys,subprocess,os
S=[]; r=subprocess.run(['wsl','-e','/usr/local/ps3dev/spu/bin/spu-nm','-n','@BO3_WSL@/build/wf2/shadow/mesh/cut.elf'],stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
for l in r.splitlines():
    p=l.split()
    if len(p)==3 and p[1] in 'tT' and int(p[0],16)>=0x27000: S.append((int(p[0],16),p[2]))
C={}; tot=0; stub=0
for l in open(sys.argv[1]):
    a,c,h=l.split(); a=int(a,16)+0x4000; c=int(c); h=int(h); tot+=c
    if 0x19260<=a<0x192d8: stub+=c
    if a>=0x27000: n=[x for x in S if x[0]<=a][-1][1]; q=C.setdefault(n,[0,0,0]); q[0]+=c; q[1]+=h; q[2]=max(q[2],h)
print('all %d, stub %d'%(tot,stub)); print('\n'.join('%-8s %10d cycles %10d instructions, one instruction at most %d times'%(k,*v) for k,v in C.items()))
