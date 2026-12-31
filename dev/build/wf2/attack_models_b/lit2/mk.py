"""mk.py [name]: the author's driver for r_draw_lit (lit.c, or mut/<name>.c) on top of MY filter -> run/<name>.bin = filt.bin + lit.bin, run/lit_o.img, run/lit_n.img (job out of the build bo3zmt33s). Own folder, the author's files are only read"""
import sys, os, subprocess, struct
B='@BO3@/build/wf2/attack_models_b/'; D=B+'lit2/'; W='@BO3_WSL@/build/wf2/attack_models_b/lit2'; S='/usr/local/ps3dev/spu/bin/spu-'
EXE=0xb81e80; IMG='@BO3@/build/wf2/models/hook/lit_bo3zmt33s.bin'; AT=0x1b1f8; END=0x1b2c8; PUTF=0x1d968; FIN=0x1b4b0; KHI=((EXE+AT&0xffff0000)-0x48000000)>>16&0xffff
def sh(c):
    r=subprocess.run(['wsl','-e','sh','-c','cd %s && '%W+c],capture_output=True,text=True,stdin=subprocess.DEVNULL,env=dict(os.environ,MSYS_NO_PATHCONV='1')); assert r.returncode==0,(r.stdout+r.stderr)[-1500:]; return r.stdout
def main(names):
    F=open(B+'filt/filt.bin','rb').read(); Y={l.split()[2]:l.split()[0] for l in open(B+'filt/filt.sym') if len(l.split())==3}
    open(D+'syms.ld','w',newline='\n').write(''.join('%s = 0x%s;\n'%(s,Y[s]) for s in 'head S_fd S_o S_oe S_fresh st out walk run swap clock_ add'.split())+'fbase = 0x27000; fpart2 = 0x2b000; fin = 0x1f2c0;\n')
    c=''
    for n in names:
        c+='%sgcc -O2 -g -DFSIZE=%d -ffast-math -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -w -T lit.ld -o x.elf %s.c syms.ld -lgcc && %sobjcopy -O binary -j .text x.elf run/%s.lit && stat -c %%s run/%s.lit && '%(S,len(F),n if n=='lit' else 'mut/'+n,S,n,n)
    sz=sh(c+'true').split(); print(dict(zip(names,sz)))
    for n in names: open(D+'run/%s.bin'%n,'wb').write(F+open(D+'run/%s.lit'%n,'rb').read())
    img=open(IMG,'rb').read(); open(D+'run/lit_o.img','wb').write(img)
    for q in sorted(set(sz)):
        sh('%sas -o stub.o --defsym KHI=%d --defsym LITN=%s stub.s && %sld -Ttext %#x --defsym LITA=0x24800 --defsym PUTF=%#x --defsym FIN=%#x -e flush -o stub.elf stub.o && %sobjcopy -O binary -j .text stub.elf stub.bin && %snm stub.elf > stub.sym'%(S,KHI,q,S,(AT&~15)+0x4000,PUTF+0x4000,FIN+0x4000,S,S))
        Z={l.split()[-1]:int(l.split()[0],16)-0x4000 for l in open(D+'stub.sym')}; b=open(D+'stub.bin','rb').read()[8:]; b=b[:Z['hookend']-Z['flush']]; assert Z['flush']==AT and Z['hookend']<=END
        d=bytearray(img); d[AT:AT+len(b)]=b; ref=EXE+Z['ref']; t=0xd98000+len(F)+(ref&0xffff); d[Z['ref']:Z['ref']+4]=struct.pack('>I',0x48000000|t-ref); d[FIN:FIN+4]=struct.pack('>I',0x32000000|((Z['litend']-FIN)>>2&0xffff)<<7)
        open(D+'run/lit_n%s.img'%q,'wb').write(d)
    for s in ('r20c33','fire33'): open(D+'run/%s.txt'%s,'w',newline='\n').write(open(B+'sim/run/%s.txt'%s).read())
    return dict(zip(names,sz))
if __name__=='__main__': main(sys.argv[1:] or ['lit'])
