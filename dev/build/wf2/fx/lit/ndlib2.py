"""ndlib.py: machine for the tests: the finished part (machine code of partlive's build) over a snapshot, in the PPE interpreter"""
import sys; sys.dont_write_bytecode=True; import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); os.environ.setdefault('BUILD','bo3zmt35s')
sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/fpload']
import struct, json, subprocess, collections, ppcrun; from snapmem import Snap
H='@BO3@/build/wf2/post/nd/'; J=json.load(open('@BO3@/build/wf2/fx/lit/pc/nd/part.json')); AT,WK=0xd57b80,0x2c9d000; NW=J['parts']['ndz']['zero']; code=open('@BO3@/build/wf2/fx/lit/pc/nd/ndz.bin','rb').read(); STUB=0xbe8680+0x5900
NM='@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe'
def symbols(elf): return {q[2]:int(q[0],16) for q in (l.split() for l in subprocess.run([NM,elf],stdin=subprocess.DEVNULL,capture_output=True,text=True).stdout.splitlines()) if len(q)==3}
sym=symbols('@BO3@/build/wf2/fx/lit/pc/nd/ndz.elf'); ITEMS=sym['ndz_items']; S2=Snap('r20')
ROLE=[struct.pack('>2I',*struct.unpack_from('>2I',code,ITEMS-AT+128+24*k)).decode() for k in range(8)]
def branch(a,t): op,s=t.split(); return 0x48000000|(sym[s]-a)&0x3fffffc|(op=='bl')
def machine(sn,fx3=False,short=True):
    """fx3: as in version 20: attack_fx's loader has already written its own programs over the game's"""
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); m.write(AT,code); m.map(WK,0x1000); m.write(WK,bytes(NW))
    if short: m.write(STUB,S2.rd(STUB,0x90)); m.write(0xdc8400,S2.rd(0xdc8400,32))
    if fx3:
        A='@BO3@/build/wf2/attack_fx/part/'; b=open(A+'fxp.bin','rb').read(); s=symbols(A+'fxp.elf'); j=json.load(open(A+'part_fxp.json')); a=int(j['at'],16); w=int(j['work'],16); m.write(a,b); m.map(w,0x1000); m.write(w,bytes(64)); r=m.call(s['.fxp_end']); assert not r.abi; print('version 20 programs written:',m.r32(w,12))
    m.keep(); return m
def hooks(m,which=('3cdc78','41f0d8')):
    for a,o,n in J['parts']['ndz']['places']:
        if a in which: x=int(a,16); assert m.r32(x)==int(o,16),(a,'%08x'%m.r32(x)); m.w32(x,branch(x,n))
def view(u):
    """the view of the picture the game is just drawing"""
    fd=u(0x195b7f0+6248); return fd,u(fd+0xda2cc)
class Pools:
    def __init__(s,S):
        s.S=S; s.u=S.u32
    def p(s,t): return [int(v) for v in s.S.words(0x14f2780+24*t,6)]
    def free(s,t):
        e=s.p(t); f=set(); q=e[5]
        while q: f.add(q); q=s.u(q)
        return f
    def items(s,t):
        e=s.p(t); f=s.free(t); return [e[0]+e[1]*i for i in range(e[2]) if e[0]+e[1]*i not in f]
    def passes(s,ts):
        """(technique, address of the pass) of a technique set"""
        for i in range(37):
            t=s.u(ts+12+4*i)
            if t:
                for k in range(s.u(t+4)&0xffff): yield i,t+8+40*k
    def args(s,p): a=s.u(p+36); return [(a+8*k,s.u(a+8*k),s.u(a+8*k+4)) for k in range(sum(s.S.rd(p+12,4)))] if a else []
