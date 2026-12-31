"""hot.py profile from to [n]: instructions of cut.elf with cycles per run of the most used instruction"""
import sys,subprocess,os,re
P={int(a,16)+0x4000:(int(c),int(h)) for a,c,h in (l.split() for l in open(sys.argv[1]))}; a0,a1=int(sys.argv[2],16),int(sys.argv[3],16)
r=subprocess.run(['wsl','-e','/usr/local/ps3dev/spu/bin/spu-objdump','-d','--start-address=%#x'%a0,'--stop-address=%#x'%a1,'@BO3_WSL@/build/wf2/shadow/cut/cut.elf'],stdin=subprocess.DEVNULL,capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout
m=max(h for a,(c,h) in P.items() if a0<=a<a1); T=0
for l in r.splitlines():
    q=re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(.*)',l)
    if q: a=int(q.group(1),16); c,h=P.get(a,(0,0)); T+=c; print('%5x %6.2f %5.2f  %s'%(a,c/m,h/m,q.group(2)))
    elif l.endswith('>:'): print(l)
print('calls',m,'cycles per call %.1f'%(T/m))
