"""ndlib.py: machine for the tests: the finished part (machine code of partlive's build) over a snapshot, in the PPE interpreter"""
import sys; sys.dont_write_bytecode=True; import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); os.environ.setdefault('BUILD','bo3zmt35s')
sys.path[:0]=['@BO3@/src/ppc','@BO3@/src','@BO3@/build/wf2/fpload']
import struct, json, subprocess, collections, ppcrun; from snapmem import Snap
H='@BO3@/build/wf2/post/nd/'; J=json.load(open(H+'part/part_ndz.json')); AT,WK=int(J['at'],16),int(J['work'],16); NW=J['parts']['ndz']['zero']; code=open(H+'part/ndz.bin','rb').read(); STUB=0xbe8680+0x5900
NM='@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe'
def symbols(elf): return {q[2]:int(q[0],16) for q in (l.split() for l in subprocess.run([NM,elf],stdin=subprocess.DEVNULL,capture_output=True,text=True).stdout.splitlines()) if len(q)==3}
sym=symbols(H+'part/ndz.elf'); ITEMS=sym['ndz_items']; S2=Snap('r20')
ROLE=[struct.pack('>2I',*struct.unpack_from('>2I',code,ITEMS-AT+128+24*k)).decode() for k in range(8)]
TALL=os.environ.get('TALL')
if TALL:                                        # the part as it stands inside of a finished program file with all other parts around it (its .parts.json tells where)
    Q_=json.load(open(TALL.replace('.elf','.parts.json')))['parts']['fxp_ndz']; AT,WK=int(Q_['at'],16),int(Q_['work'],16); sym={k:int(v,16) for k,v in Q_['sym'].items()}; ppcrun.BASE=TALL
    with open(TALL,'rb') as f_: f_.seek(AT-0x10000); code=f_.read(Q_['size'])
    ITEMS=sym['ndz_items']; J=json.load(open(H+'final/part.json')); assert Q_['size']==len(open(H+'part/ndz.bin','rb').read()) and [ROLE[k]==struct.pack('>2I',*struct.unpack_from('>2I',code,ITEMS-AT+128+24*k)).decode() for k in range(8)]==[True]*8
def branch(a,t): op,s=t.split(); return 0x48000000|(sym[s]-a)&0x3fffffc|(op=='bl')
def machine(sn,fx3=False,short=True):
    """fx3: as in version 20: attack_fx's loader has already written its own programs over the game's"""
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/'+sn); m.write(AT,code); m.map(WK,0x1000); m.write(WK,bytes(NW))
    if TALL:                                    # own places back to the game's words (hooks() sets them), work memory of all parts as at the start of the program
        for a,o,n in J['parts']['ndz']['places']: x=int(a,16); assert m.r32(x)==branch(x,n),(a,'%08x'%m.r32(x)); m.w32(x,int(o,16))
        assert m.read(AT,len(code))==code; m.map(0x2c96600,0x8000); m.write(0x2c96600,bytes(0x8000)); assert m.read(STUB,0x90)==S2.rd(STUB,0x90),'shortener'
        if m.read(0xdc8400,32)!=S2.rd(0xdc8400,32): print('head of the shortener: here',m.read(0xdc8400,32).hex(' ',4),'| r20',S2.rd(0xdc8400,32).hex(' ',4))
        fx3=False
    elif short: m.write(STUB,S2.rd(STUB,0x90)); m.write(0xdc8400,S2.rd(0xdc8400,32))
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
