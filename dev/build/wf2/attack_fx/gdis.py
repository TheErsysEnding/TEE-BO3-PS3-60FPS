"""dis.py from to: listing of a piece of the game (objdump in WSL)"""
import sys,subprocess,struct
a,b=int(sys.argv[1],16),int(sys.argv[2],16); d=open('@BO3@/input/EBOOT.elf','rb'); d.seek(a-0x10000); open('x/dis.bin','wb').write(d.read(b-a))
r=subprocess.run(['wsl','-e','sh','-c','/usr/local/ps3dev/ppu/bin/ppu-objdump -D -b binary -m powerpc -EB --adjust-vma=%#x @BO3_WSL@/build/wf2/attack_fx/x/dis.bin'%a],stdin=subprocess.DEVNULL,capture_output=True,text=True); print('\n'.join(x[:80] for x in r.stdout.split('\n')[7:]))
