"""mktall.py: the drawing job r_draw_lit and the shortener job out of build/patch/zm_talls.elf (all parts together): images next to those of bo3zmt35s, differences, translation for the PC"""
import sys, struct; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/post/nd/lit']; from elfppc import Elf
H='@BO3@/build/wf2/post/nd/lit/'; E=Elf('@BO3@/build/patch/zm_talls.elf'); g=lambda a,n: b''.join(struct.pack('>I',E.u(a+4*i)) for i in range(n//4))
def show(n,a,b,at):
    D=[i for i in range(0,len(b),4) if a[i:i+4]!=b[i:i+4]]; P=[]
    for i in D:
        if P and i-P[-1][1]<=16: P[-1][1]=i
        else: P.append([i,i])
    print(n,len(D),'words different from bo3zmt35s:',[('%x'%(at+x),'%x'%(at+y+4)) for x,y in P][:40])
L=g(0xb81e80,132704); open(H+'lit_t.bin','wb').write(L); show('r_draw_lit',open(H+'lit35.bin','rb').read(),L,0xb81e80)
P=g(0xbe8680,32672); open(H+'pat_t.bin','wb').write(P); show('shortener job',open(H+'pat35.bin','rb').read(),P,0xbe8680)
F=g(0xdc8400,0x2220); open(H+'fpo_t.bin','wb').write(F); show('shortener',open(H+'fpo35.bin','rb').read(),F,0xdc8400); print('head',F[:64].hex(' ',4))
if 'build' in sys.argv:
    import jr; jr.build('lt',L)
    if P!=open(H+'pat35.bin','rb').read() or F!=open(H+'fpo35.bin','rb').read():
        from mkjob import make; make('pt',[H+'pat_t.bin@4000',H+'fpo_t.bin@20e00'])
