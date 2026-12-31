"""dis.py from to : disassembly of the unpatched program, short form"""
import sys,subprocess
def dis(a,b,f='@BO3@/input/EBOOT.elf'):
    r=subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe','-d','--start-address=%#x'%a,'--stop-address=%#x'%b,f],capture_output=True,text=True).stdout; O=[]
    for l in r.split('\n'):
        q=l.split('\t')
        if len(q)>=3 and 'nop' not in l: O.append(q[0].strip()+' '+' '.join(q[2:])[:60])
    return O
if __name__=='__main__': print('\n'.join(dis(int(sys.argv[1],16),int(sys.argv[2],16))))
