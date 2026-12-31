"""mkpm.py: assembles code for the kernel of the job queue at an LS address -> words; ls2va(a) = address in the image of the ELF (b0a100 = LS a00)"""
import sys, os, re, struct, subprocess
D='@BO3@/build/wf1/attack_cache/pm/'; B='@SDK@/cell/host-win32/spu/bin/spu-lv2-'; ELF='@BO3@/build/patch/zm_t35s.elf'
ls2va=lambda a:a-0xa00+0xb0a100
_E=open(ELF,'rb').read(); IMG=_E[0xb0a100-0x10000:0xb0a100-0x10000+0x1dc0]; old=lambda a:struct.unpack_from('>I',IMG,a-0xa00)[0]
def run(*a):
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: sys.exit(' '.join(a)+'\n'+r.stdout+r.stderr)
    return r.stdout
def asm(src,at,defs=()):
    n=D+'o/'+os.path.basename(src)[:-2]+'_%d'%os.getpid(); os.makedirs(D+'o',exist_ok=True); s=open(D+src).read(); F=sorted(set(re.findall(r'\bf([0-9a-f]{3,4})\b',s)))
    pad=at&127; at-=pad; open(n+'.pad.S','w',newline='\n').write(' .text\n .skip %d\n'%pad+s); run(B+'gcc.exe','-c','-x','assembler-with-cpp',*['-D'+d for d in defs],'-o',n+'.o',n+'.pad.S')
    open(n+'.ld','w',newline='\n').write('SECTIONS { . = %#x; .text : { *(.text) } /DISCARD/ : { *(.SpuGUID) *(.note*) } }\n'%at)
    run(B+'ld.exe','-nostdlib','-e','0','-T',n+'.ld',*[x for f in F for x in ('--defsym','f%s=0x%s'%(f,f))],'-o',n+'.elf',n+'.o'); run(B+'objcopy.exe','-O','binary','-j','.text',n+'.elf',n+'.bin')
    sym={l.split()[2]:int(l.split()[0],16) for l in run(B+'nm.exe',n+'.elf').splitlines() if len(l.split())==3}; b=open(n+'.bin','rb').read(); [os.remove(n+x) for x in ('.o','.pad.S','.ld','.elf','.bin')]; return b[pad:],sym
def br(a,t,link=0): d=(t-a)//4; return (0x33000000 if link else 0x32000000)|(d&0xffff)<<7
def dis(b,at):
    f=D+'o/x%d.bin'%os.getpid(); open(f,'wb').write(b); t=run(B+'objdump.exe','-D','-b','binary','-m','spu','--adjust-vma=%#x'%at,f); os.remove(f); return t
