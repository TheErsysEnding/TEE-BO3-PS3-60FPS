"""spuasm.py from to [folder] [blob]: machine code of the SPE part with cycles per run from the rebuild"""
import subprocess,os,re,sys
a0,a1=int(sys.argv[1],16),int(sys.argv[2],16); D=sys.argv[3] if len(sys.argv)>3 else 'spe2'; b=sys.argv[4] if len(sys.argv)>4 else 'fx.blob'
P={int(a,16):(int(c),int(h)) for a,c,h in (l.split() for l in open('@BO3@/build/%s/prof_%s.txt'%(D,b)))}
o=subprocess.run(['wsl','-e','/usr/local/ps3dev/spu/bin/spu-objdump','-d','--start-address=%d'%a0,'--stop-address=%d'%(a1+4),'@BO3_WSL@/build/%s/fpo.elf'%D],capture_output=True,text=True,env=dict(os.environ,MSYS_NO_PATHCONV='1')).stdout; t=0
for l in o.splitlines():
    m=re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*)',l)
    if m: a=int(m[1],16); c,h=P.get(a,(0,1)); t+=c/h; print('%x %6.1f %6.1f  %s %s'%(a,c/h,t,m[2],m[3].split('#')[0]))
