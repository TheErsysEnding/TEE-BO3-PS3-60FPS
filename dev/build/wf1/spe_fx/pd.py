"""pd.py from to: main processor code of the original (after the relocation nothing moves), short"""
import sys, struct, subprocess, re
E=open('@BO3@/input/EBOOT.elf','rb').read(); a,b=int(sys.argv[1],16),int(sys.argv[2],16)
open('out_pd.bin','wb').write(E[a-0x10000:b-0x10000])
t=subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe','-D','-b','binary','-m','powerpc:common64','-EB','--adjust-vma=%#x'%a,'out_pd.bin'],capture_output=True,text=True).stdout
for l in t.splitlines():
    m=re.match(r'\s*([0-9a-f]+):\t[0-9a-f ]+\t(.*)',l)
    if m: print(m[1],m[2].replace('\t',' '))
