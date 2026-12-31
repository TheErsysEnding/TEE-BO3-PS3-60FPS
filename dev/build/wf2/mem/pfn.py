"""pfn.py from to [w]: compact disassembly of PPU code, 3 columns"""
import sys, subprocess, io, contextlib, re
sys.path.insert(0,'@BO3@/build/wf2/mem')
a,b=sys.argv[1],sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else 44
o=subprocess.run([sys.executable,'@BO3@/build/wf2/mem/ppcdis.py',a,b],capture_output=True,text=True).stdout.splitlines()
o=[re.sub(r'\s+',' ',l[:7]+l[16:]).strip() for l in o]
for i in range(0,len(o),4): print(' | '.join('%-*s'%(W,s[:W]) for s in o[i:i+4]))
