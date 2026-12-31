"""world.py: bench of the checker attack_lamp, second form: both picture blocks and both command memories, as in the game.
Both snapshots hold two finished pictures behind each other (r20: 6ecd, 6ece; fire: 98ea, 98eb).  One call = the work of the drawing thread for one picture at the place of the lamps (3dc0dc with our hook).
  other = what the main processor has done with the memory of the last picture at this moment: 'old' nothing yet, 'begun' the next picture has begun, its lists do not lie over the lists of the lamps yet, 'gone' the memory is in use again
  mine  = the lists of this picture are finished already
KDIR = folder with keep.bin / keep.elf / part.json"""
import sys, struct, json, os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/sim', '@BO3@/build/wf2/sim/lamp']; sys.dont_write_bytecode = True
import ppcrun
KDIR = os.environ.get('KDIR', '@BO3@/build/wf2/attack_lamp/part/'); KDIR += '' if KDIR.endswith('/') else '/'
BUILD = os.environ.get('BUILD', 'bo3zmt35s'); ELF = '@BO3@/build/%s.elf' % BUILD
J = json.load(open(KDIR + 'part.json')); AT, WK = int(J['at'], 16), int(J['work'], 16); ZERO = J['parts']['keep']['zero']; SL = (ZERO - 32) // 4; code = open(KDIR + 'keep.bin', 'rb').read()
sym = {l.split()[2]: int(l.split()[0], 16) for l in ppcrun.wsl('cd %s && /usr/local/ps3dev/ppu/bin/ppu-nm keep.elf' % KDIR.replace('C:/', '/mnt/c/')).splitlines() if len(l.split()) == 3}
bad = 0; good = 0
def say(ok, *a):
    global bad, good
    bad += not ok; good += bool(ok); print('  ', 'ok   ' if ok else 'WRONG', *a, flush=True); return ok
class B:
    """one picture block"""
    def __init__(s, m, view):
        s.v = view; s.I = m.r32(view + 1904); s.d = m.r32(m.r32(view + 1908) + 4200); s.pool = m.r32(s.d + 0xca508); s.num = m.r32(s.d + 0xca60c); s.eye = s.d + 0x85100
        s.recs = s.d + 0xda2d0 + 1872 * m.r32(view + 388) + 128; s.heads = [m.r32(s.recs + 48 * t + 20) for t in range(25, 29)]; s.used = m.r32(s.d + 0xda268)
class World:
    def __init__(s, sn):
        m = s.m = ppcrun.Machine(ELF, snap='@BO3@/logs/snap/' + sn); s.sn = sn; s.b = sorted((B(m, v) for v in (0x1b7e510, 0x1b7ef40)), key=lambda x: x.num); s.links = []; s.P = 0x1000
        try: m.map(WK & ~0xfff, 0x2000)
        except Exception: pass
        m.write(AT, code); m.write(WK, bytes(ZERO)); s.old = m.r32(0x3dc198)
        def link(q): s.links.append(struct.unpack('>12I', q.read(q.regs.r[4] & 0xffffffff, 48))[5]); return 0
        m.hook(0x3e57f0, py=link); m.hook(0x421594, ret=0); m.keep()
        m.write = m.poke; m.w32 = lambda a, *x: m.poke(a, struct.pack('>%dI' % len(x), *[y & 0xffffffff for y in x])); m.wf = lambda a, *x: m.poke(a, struct.pack('>%df' % len(x), *x))
    def fresh(s, on=0, hook=True, P=0x1000): s.m.reset(); s.m.w32(0x3dc198, 0x48000000 | (sym['.lk_link'] - 0x3dc198) & 0x3fffffc | 1 if hook else s.old); s.m.w32(WK, on); s.P = P
    def block(s, P): return s.b[P & 1]
    def pic(s, P=None, other='begun', mine=False, full=False):
        """picture P (default: the next one) -> tuple of the maps that are drawn"""
        m = s.m
        if P is None: s.P += 1
        else: s.P = P
        P = s.P; b, o = s.block(P), s.block(P + 1)
        m.w32(b.d + 0xca60c, P); m.w32(b.d + 0xda268, 0x37c000 if full else b.used)
        for h in b.heads: m.w32(h, (0x20000000 | (h + 128 - 0x30000000)) if mine else 0x20000000 | (h - 0x30000000)); m.w32(h + 12, P)
        if other == 'old': m.w32(o.d + 0xca60c, P - 1)
        else: m.w32(o.d + 0xca60c, P + 1); m.w32(o.d + 0xda268, 0x4000 if other == 'begun' else 0x40000)
        if other == 'gone':
            for h in o.heads: m.w32(h + 12, P + 1); m.w32(h, 0x20000000 | (h - 0x30000000))
        s.links.clear(); s.m.cyc = 0; r = s.r = m.call(0x3dc0dc, b.d, b.v, check=False); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi, r)
        x = tuple(b.heads.index(h) if h in b.heads else ('no list', h) for h in s.links)
        for h in b.heads: m.w32(h, 0x20000000 | (h + 128 - 0x30000000))                # the job is finished before the next picture
        return x
    def words(s): return s.m.r32(WK, 8)
    def slot(s, i): return s.m.r32(WK + 32 + SL * i, 16)
    def keys(s, b, i): r = b.I + 48 * (25 + i); n, k = s.m.r32(r + 4), s.m.r32(r); return k, [s.m.r32(k + 8 * j, 2) for j in range(n)]
if __name__ == '__main__':
    for sn in ('r20', 'fire'):
        w = World(sn); m = w.m; print(sn, ['block %x view %x picture %x command memory %x used %x lists %s' % (b.d, b.v, b.num, b.pool, b.used, ' '.join('%x' % (h - b.pool) for h in b.heads)) for b in w.b])
        w.fresh(); D = [w.pic() for _ in range(10)]; print('   ten pictures, the two real ones by turns:', D, 'words', w.words()); print('   states', [w.slot(i)[:8] for i in range(4)]); m.close()
