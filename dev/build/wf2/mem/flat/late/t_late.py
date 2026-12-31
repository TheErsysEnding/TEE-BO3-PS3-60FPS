"""t_late.py [final]: runs late_end and late_new (machine code of the live part or of the form for the patch) in the interpreter on the memory of the running game (r20) with the game's own queue function;
looks at what lies in the queue of the SPEs afterwards, when the start is left out (chip has no work) and when somebody waits (for whom)"""
import sys, struct; sys.path[:0]=['@BO3@/src/ppc']
import ppcrun, re
FIN='final' in sys.argv; AT=0xda8000; W=0x2c9e400; Q=0xe46810; P='@BO3@/build/wf2/mem/flat/late/%s/'%('final' if FIN else 'part')
import subprocess
SY={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe',P+'late.elf'],capture_output=True,text=True).stdout.splitlines() if len(l.split())==3}
END,NEW,PROG=SY['late_end'],SY['late_new'],SY['late_prog']; PSIZE=len(open('@BO3@/build/wf2/mem/flat/late/late.bin','rb').read())
m=ppcrun.Machine('@BO3@/build/bo3zmt35s.elf', snap='@BO3@/logs/snap/r20'); code=open(P+'late.bin','rb').read(); m.write(AT,code); m.write(W,bytes(320)); log=[]
assert code[PROG-AT:PROG-AT+PSIZE]==open('@BO3@/build/wf2/mem/flat/late/late.bin','rb').read()
CTL=0x50000000; m.map(CTL,0x1000); m.hook(0xa39f74,ret=CTL+0x40)          # control registers of the chip
m.hook(0x61e7cc,ret=0x55); fd=m.r32(0xe0be58)
if not m.mapped(0x1b7e508): m.map(0x1b7e508&~0xfff,0x1000)
def chip(put,get): m.w32(CTL+0x40,put); m.w32(CTL+0x44,get)
fail=0
def check(c,t):
    global fail
    if not c: fail+=1; print('  WRONG:',t)
    else: print('  ok:',t)
def nodes(q):
    out=[]; a=m.r32(q+0x18)
    while True:
        n=m.r32(a)
        if not n or n==q+8 or len(out)>20: break
        out.append(n); a=n
    return out
def start(jobs,busy):
    chip(0x1000,0x1000 if not busy else 0x800)
    if not FIN: m.w32(W+0x100,jobs)
    c=m.r32(Q+48); m.call(END); return m.r32(Q+48)-c
print('fd %x, limit %x, functions %x %x, program %x size %x'%(fd,m.r32(0x1b7e508),END,NEW,PROG,PSIZE))
if FIN:
    check(start(2,False)==0,'chip has no work: no job')
    n=2; mask=0xe1ffffff; sw=0; check(start(2,True)==2,'chip busy: two jobs')
else:
    check(start(0,True)==0,'switch off: no job'); check(start(0x12,False)==0,'switch 12, chip has no work: no job'); check(tuple(m.r32(W+0x10c,2))==(0,1),'counted as without work')
    m.w32(W+0x104,0x10); m.w32(W+0x108,4); mask=0xe1ffffef; sw=4; n=2; check(start(0x12,True)==2,'switch 12, chip busy: two jobs'); check(tuple(m.r32(W+0x10c,2))==(1,1),'counted')
check(tuple(m.r32(W+0xd8,2))==(n,0),'open jobs of the program'); check(m.r32(W+0xf0)==fd,'picture of the jobs written down')
hit=0
for a in nodes(Q):
    for o in range(0,32,4):
        e=m.r32(a+o,32)
        if e[3]==W+0xc0: hit+=1; check(e[30]==PROG and e[31]==PSIZE and e[7]==W+0x90 and e[1]==0 and tuple(e[12:17])==(fd,mask,0x35c000,sw,W),'element at %x+%x: command %s program %x size %x queue record %x'%(a,o,[hex(x) for x in e[12:17]],e[30],e[31],e[7]))
check(hit==n,'%d elements'%hit)
# the jobs are open: who waits?
other=0x1a8ac80 if fd==0x1997400 else 0x1997400; seen=[]
m.hook(0x61e53c,py=lambda mm: (seen.append(('wait',mm.regs.r[3])),0)[1])
m.hook(0x40ab60,py=lambda mm: (seen.append(('goes on',mm.regs.r[3])),0)[1])
def new(block,openjobs):
    seen.clear(); m.w32(0xe0be58,block); m.w32(W+0xd8,openjobs); m.w32(W+0xdc,0); m.call(NEW,0x12345678); return list(seen)
G=('goes on',0x12345678)
r=new(other,2); check(r==[G],'new picture takes the other block, jobs open: nobody waits %s'%r)
r=new(fd,2); check(r==[('wait',W+0xd8),G],'new picture takes the block of the open jobs: waits, then goes on with the same value %s'%[(a,hex(b)) for a,b in r])
r=new(fd,0); check(r==[G],'same block, no job open: nobody waits')
m.w32(W+0xf0,0); r=new(fd,0); check(r==[G],'first picture of all (nothing started yet)')
# the next picture: jobs of the last one still open -> late_end waits for them before it starts new ones
m.w32(W+0xf0,other); m.w32(W+0xd8,1); m.w32(0xe0be58,fd); seen.clear(); k=start(0x12,True); check(k==n and seen==[('wait',W+0xd8)] and m.r32(W+0xf0)==fd,'jobs of the last picture still open: late_end waits for them, then starts %d'%k)
print('wrong',fail); m.close()
