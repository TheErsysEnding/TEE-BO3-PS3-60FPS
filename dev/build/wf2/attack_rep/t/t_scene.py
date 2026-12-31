"""t_scene.py [r20|fire] : the scene function of the game (3ce6d0) with part rep in the interpreter, on the memory of both snapshots.
The main stream it writes (jumps between its own pieces followed, every joined list = one item, the jump back checked) must be the stream of the game plus
{1a8 feed0000} in front of and {1a8 bad68000} behind every list and the table of rep_fill at its place. Then the same with the stream full at every possible word."""
import sys, struct, os, json; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); A=sys.argv[1:]; sys.argv=sys.argv[:1]
sys.path[:0]=['@BO3@/src/ppc','@BO3@/build/wf2/sim','@BO3@/build/wf2/sim/lamp','@BO3@/src']
import ppcrun, lists
ELF=os.environ.get('ELF','@BO3@/build/bo3zmt36s.elf'); P=os.environ.get('REPDIR','@BO3@/build/wf2/attack_rep/'); bad=0
def say(ok,*a):
    global bad
    bad+=not ok; print('  ','ok   ' if ok else 'WRONG',*a)
def syms(f): return {l.split()[2]:int(l.split()[0],16) for l in ppcrun.wsl('cd @BO3_WSL@/%s && /usr/local/ps3dev/ppu/bin/ppu-nm rep.elf'%f[len('@BO3@/'):]).splitlines() if len(l.split())==3}
LIVE,FIN=syms(P+'part'),syms(P+'final')
class T:
    def __init__(s,sn):
        m=s.m=ppcrun.Machine(ELF,snap='@BO3@/logs/snap/'+sn); s.d,V=lists.views(m); s.v=[v for v in V if 0x1000000<m.r32(v+1904)<0x2ca0000 and m.r32(v+388)<4][0]
        s.ctx=m.r32(0x2c7dd80); m.map(0x50000000,0x40000); m.map(0xc0000000,0x10000000); m.map(0x3a000000,0x100000)
        def a2o(q): q.write(q.regs.r[4]&0xffffffff,struct.pack('>I',(q.regs.r[3]&0xffffffff)-0x30000000&0xffffffff)); return 0
        m.hook(0xa39f74,ret=0x50000100); m.hook(0xa39d74,py=a2o); m.hook(0x62d0b8,ret=0); m.hook(0x5d6950,ret=0); m.hook(0xa39db4,ret=1000); m.hook(0xa39eb4,ret=0x39d00000)
        s.J=[]; s.CB=[]; s.over=0
        def wait(q):                                                     # called by all joiners directly before 3e57f0, the list stands on their stack
            for p in (q.regs.r[30]&0xffffffff,(q.regs.r[1]&0xffffffff)+112):
                if p&3 or not q.mapped(p,48): continue
                j=struct.unpack('>12I',q.read(p,48))
                if j[0]!=j[5] or not 0x30000000<j[5]<0x40000000: continue
                s.J.append(j)
                if s.over: q.write(p+8,struct.pack('>I',j[1]+4))          # 'over': every list looks as if its memory had been full: 3e57f0 then writes a scissor behind the jump
                break
            return 0
        m.hook(0x421594,py=wait)
        # the library's 'stream is full' function: next piece of 16 KB at 50010000.. seen from the chip as 3e000000 (the interpreter only needs the words)
        def full(q):
            c=q.regs.r[3]&0xffffffff; b,e,u,f=struct.unpack('>4I',q.read(c,16)); n=q.regs.r[4]&0xffffffff; s.CB.append((u,e,n)); a=s.nextp; s.nextp+=0x4000; q.write(u,struct.pack('>I',0x20000000|a-0x30000000)); q.write(c,struct.pack('>3I',a,a+0x3ff0,a)); return 0
        s.full=full; s.nextp=0; m.hook(0x403f0c,py=full); m.keep(); s.start=m.r32(s.ctx+8)
    def part(s,which):
        m=s.m; m.reset()
        if which:
            sy,f,at=(LIVE,P+'part/rep.bin',0xd93000) if which=='live' else (FIN,P+'final/rep.bin',0xd93400); m.poke(at,open(f,'rb').read()); s.sy=sy
            m.poke(0x3e57f0,struct.pack('>I',0x48000000|sy['rep_list']-0x3e57f0&0x3fffffc)); m.poke(0x3ceb78,struct.pack('>I',0x48000001|sy['rep_fill']-0x3ceb78&0x3fffffc))
            if which=='live': m.poke(0x2c9e580,bytes(16))
    def run(s,which=None,sw=1,room=None,again=False):
        """-> list of items of the main stream"""
        m=s.m
        if not again: s.part(which)
        if which=='live': m.poke(0x2c9e580,struct.pack('>2I',sw,s.latch))
        s.J.clear(); s.CB.clear(); s.nextp=0x3a000000;
        if room is not None: m.poke(s.ctx+4,struct.pack('>I',s.start+room))
        r=s.r=m.call(0x3ce6d0,s.v,check=False,limit=80000000); assert r.stop=='ret' and set(r.abi)<={'r2'},(r.stop,r.abi,r,'%x %x'%(r.regs.pc,r.regs.lr),m.chain(r.regs))
        return s.items(s.start,m.r32(s.ctx+8))
    def items(s,a,end):
        m=s.m; O=[]; n=0; C={}
        def rd(x):                                                       # words out of blocks of 4 KB, one read per block
            p=x&~0xfff
            if p not in C:
                if not m.mapped(p,0x1000): raise SystemExit('lost at %x, last items %s, full: %s'%(x,[tuple('%x'%y if isinstance(y,int) else y for y in z[:6]) for z in O[-6:]],['%x %x %x'%c for c in s.CB]))
                C[p]=struct.unpack('>1024I',m.read(p,0x1000))
            return C[p][(x&0xfff)>>2]
        while a!=end:
            n+=1; assert n<60000,('no end',hex(a),O[-3:])
            w=rd(a)
            if w&0xe0000003==0x20000000:
                t=0x30000000+(w&0x1ffffffc)
                if not (0x30001200<=t<0x30041200 or 0x3a000000<=t<0x3a100000):                 # out of the main stream: a list; its word 20 leads back behind the jump
                    back=rd(t+20); O.append(('LIST',t)); assert back==(0x20000000|a+4-0x30000000),('jump back of list %x: %08x, expected behind %x'%(t,back,a))
                    a+=4; continue
                
                if t==a: O.append(('WAITS',)); a+=4; continue
                a=t; continue
            if w&3==2: O.append(('call',w)); a+=4; continue
            c=w>>18&0x7ff; me=w&0xfffc
            if not c: O.append(('nop',w)); a+=4; continue
            O.append((me|(0x10000 if w&0x40000000 else 0),)+tuple(rd(a+4+4*i) for i in range(c))); a+=4+4*c
        return O
