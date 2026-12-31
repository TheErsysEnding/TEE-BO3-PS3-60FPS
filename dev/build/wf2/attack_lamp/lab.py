"""lab.py: the bench of the checker attack_lamp: the function 3dc0dc of the game with the hook of the lamp maps in the PPE interpreter, on the snapshots r20 and fire.
KDIR = folder with keep.bin / keep.elf / part.json (default: the author's version of 01:51)"""
import sys, struct, json, os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/shadow', '@BO3@/build/wf2/sim', '@BO3@/build/wf2/sim/lamp']; sys.dont_write_bytecode = True
import ppcrun, lists
KDIR = os.environ.get('KDIR', '@BO3@/build/wf2/attack_lamp/orig_0151/'); KDIR += '' if KDIR.endswith('/') else '/'
BUILD = os.environ.get('BUILD', 'bo3zmt35s'); ELF = '@BO3@/build/%s.elf' % BUILD
J = json.load(open(KDIR + 'part.json')); AT, WK = int(J['at'], 16), int(J['work'], 16); ZERO = J['parts']['keep']['zero']; code = open(KDIR + 'keep.bin', 'rb').read()
wd = KDIR.replace('C:/', '/mnt/c/')
sym = {l.split()[2]: int(l.split()[0], 16) for l in ppcrun.wsl('cd %s && /usr/local/ps3dev/ppu/bin/ppu-nm keep.elf' % wd).splitlines() if len(l.split()) == 3}
bad = 0; good = 0
def say(ok, *a):
    global bad, good
    bad += not ok; good += bool(ok); print('  ', 'ok   ' if ok else 'WRONG', *a, flush=True)
class T:
    def __init__(s, sn):
        m = s.m = ppcrun.Machine(ELF, snap='@BO3@/logs/snap/' + sn); s.sn = sn; s.d, V = lists.views(m); s.v = [v for v in V if 0x1000000 < m.r32(v + 1904) < 0x2ca0000 and m.r32(v + 388) < 4][0]; s.I = m.r32(s.v + 1904); s.links = []; s.waits = 0; s.pool = m.r32(s.d + 0xca508); s.eye = s.d + 0x85100
        try: m.map(WK & ~0xfff, 0x2000)
        except Exception: pass
        m.write(AT, code); m.write(WK, bytes(ZERO)); s.old = m.r32(0x3dc198)
        def link(q): s.links.append((q.regs.r[3] & 0xffffffff, q.read(q.regs.r[4] & 0xffffffff, 48))); return 0
        def wait(q): s.waits += 1; s.wa = q.regs.r[3] & 0xffffffff; return 0
        m.hook(0x3e57f0, py=link); m.hook(0x421594, py=wait); s.pic = m.r32(s.d + 0xca60c); m.keep()
        m.write = m.poke; m.w32 = lambda a, *x: m.poke(a, struct.pack('>%dI' % len(x), *[y & 0xffffffff for y in x])); m.wf = lambda a, *x: m.poke(a, struct.pack('>%df' % len(x), *x))
        s.recs = s.d + 0xda2d0 + 1872 * m.r32(s.v + 388) + 128
        s.starts = [m.r32(s.recs + 48 * (25 + i) + 20) for i in range(4)]
    def hooked(s, on): s.m.w32(0x3dc198, 0x48000000 | (sym['.lk_link'] - 0x3dc198) & 0x3fffffc | 1 if on else s.old)
    def go(s, pic=None, heads=True):
        """one picture -> tuple of the maps that are drawn.  heads: the finished lists carry the number of the picture, as the game writes it"""
        if pic is not None:
            s.m.w32(s.d + 0xca60c, pic & 0xffffffff)
        s.links.clear(); s.waits = 0; r = s.r = s.m.call(0x3dc0dc, s.d, s.v, check=False); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi, r)
        if pic is not None and heads:      # afterwards the lists of this picture stand in the memory with this number (the main thread wrote it when it gave out the list)
            for a in s.starts: s.m.w32(a + 12, pic)
        return tuple(s.starts.index(struct.unpack('>12I', x)[5]) if struct.unpack('>12I', x)[5] in s.starts else ('no list', struct.unpack('>12I', x)[5]) for _, x in s.links)
    def keys(s, i): n, k = s.m.r32(s.I + 48 * (25 + i) + 4), s.m.r32(s.I + 48 * (25 + i)); return k, [s.m.r32(k + 8 * j, 2) for j in range(n)]
    def slot(s, i): return s.m.r32(WK + 32 + (ZERO - 32) // 4 * i, 4)
    def fresh(s, on=1): s.m.reset(); s.hooked(1); s.m.w32(WK, on)
