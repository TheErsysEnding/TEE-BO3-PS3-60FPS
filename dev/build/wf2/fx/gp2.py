"""gp2.py from to [snapshot]: disassembly of the game's program from a snapshot (own tool, uses gp.py's decoder if there is one)"""
import sys,subprocess,struct,os; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload']
from snapmem import Snap; S=Snap(A[2] if len(A)>2 else 'fire'); a,b=int(A[0],16),int(A[1],16); open('@BO3@/build/wf2/fx/x/gp2.bin','wb').write(S.rd(a,b-a))
r=subprocess.run(['wsl','-e','sh','-c','/usr/local/ps3dev/ppu/bin/ppu-objdump -b binary -m powerpc:common64 -EB -D --adjust-vma=%#x @BO3_WSL@/build/wf2/fx/x/gp2.bin'%a],stdin=subprocess.DEVNULL,capture_output=True); t=r.stdout.decode()
for l in t.split('\n')[7:]:
    q=l.split('\t')
    if len(q)>=3: print(q[0].strip()[-7:],' '.join(q[2:]))
