"""pd.py from to [elf]: disassembly of a piece of the main program"""
import sys,struct,subprocess,os; import numpy as np; sys.path[:0]=['@BO3@/src','@BO3@/src/layout','@BO3@/src/patch']
from seg import off
H='@BO3@/build/wf2/attack_order4/run/'; e=sys.argv[3] if len(sys.argv)>3 else '@BO3@/build/patch/zm_t35s.elf'; f=np.memmap(e,'u1','r'); a,b=int(sys.argv[1],16),int(sys.argv[2],16)
open(H+'pd.bin','wb').write(f[off(f,a):off(f,a)+b-a].tobytes())
r=subprocess.run(['wsl','-e','sh','-c','/usr/local/ps3dev/ppu/bin/ppu-objdump -D -b binary -m powerpc:common64 -EB --adjust-vma=0x%x @BO3_WSL@/build/wf2/attack_order4/run/pd.bin'%a],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1'))
for l in r.stdout.split('\n')[7:]:
    x=l.split('\t')
    if len(x)>2: print(x[0].strip(),x[1].replace(' ',''),' '.join(x[2:]))
