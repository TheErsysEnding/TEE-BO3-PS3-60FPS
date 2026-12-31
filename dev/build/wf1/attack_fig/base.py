"""base.py: my rig for part fig: one machine with both threads (main = client ray 1932c0, server = 5f0c58) stopped at the entry of the ray function; parts are built in my own folder"""
import sys, os, struct, random, math, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); ME = '@BO3@/build/wf1/attack_fig/'
sys.path.insert(0, '@BO3@/build/wf1/r2_rays')
import mk; mk.D = ME                                                            # sources are the copies in my folder, nothing of the author is written
from rig import *
from cap import at
AT, WORK = 0xd3ed00, 0x2c9b900; WLO, WHI = 0x2c96540, 0x2ca0000; M32 = 0xffffffff
CL, SV = 0x1932c0, 0x5f0c58
def both(snap):
    """machine with the program zm_t35s, state = main thread at its first client ray AND server at its first ray; -> m, regs of main, regs of server"""
    m = rig(snap, 'server'); m.option("cleanstack", 0)
    RS = at(m, 'server', SV, 1)
    m.thread('main'); m.skipjobs(); m.quiet()
    m.hook(CL, stop=True); r = m.call(0xd5d68, 0, check=False); assert r.stop in ('hook', 'addr') and r.regs.pc == CL, m.where(r); m.unhook(CL); m.keep(); m.ext(); RM = r.regs.copy(); RM.lr = 0xfffffff0
    return m, RM, RS
def part(m, at=AT, work=WORK, cdefs=(), zero=10240, **d):
    """code + empty table into the machine -> words, symbols"""
    b, y = mk.build('fig', at, tuple(cdefs), WORK=work, STAT=1, **d); m.write(at, b); m.write(work, bytes(zero))
    W = [(a, mk.old(a), w) for a, w in mk.places('fig', y)]
    for a, o, w in W: assert m.r32(a) == o, '%x' % a
    return W, {k.lstrip('.'): v for k, v in y.items() if at <= v < at + len(b)}, len(b)
def words(m, W, on):
    for a, o, w in W: m.w32(a, w if on else o)
def targets(m, side):
    T = []
    if side == 'client':
        cg = m.r32(0xf373fc)
        for n in range(1, 1022):
            o = cg + 1592 * n
            if m.r32(o + 592) == n: b = m.rf(o + 64, 6); T.append((n, [(b[i] + b[i + 3]) / 2 for i in range(3)], m.read(o + 2, 1)[0], [abs(b[i + 3] - b[i]) / 2 for i in range(3)]))
    else:
        base, sz = m.r32(0x249d3d0), m.r32(0x249d3d4)
        for n in range(1, 1022):
            e = base + sz * n; f = struct.unpack('>H', m.read(e + 464, 2))[0]
            if m.r32(e) == n and f & 6: b = m.rf(0x24933d0 + 32 * n + 8, 6); T.append((n, [(b[i] + b[i + 3]) / 2 for i in range(3)], m.read(e + 506, 1)[0], [abs(b[i + 3] - b[i]) / 2 for i in range(3)]))
    return [t for t in T if all(abs(x) < 50000 for x in t[1])]
MASK = [0x280a893, 0x2280e803, 0x280e813, 0x280b001, 0x2806831, 0x1, 0x2000, 0x10, 0x2280e893, 0xffffffff, 0x0]
def ray(rnd, T, wide=1.0):
    t = rnd.choice(T); h = [min(max(x, 4), 60) for x in t[3]]; c = [t[1][i] + rnd.uniform(-1, 1) * h[i] * wide for i in range(3)]; a, z = rnd.uniform(0, 2 * math.pi), rnd.gauss(0, 0.5); d = [math.cos(a) * math.cos(z), math.sin(a) * math.cos(z), math.sin(z)]
    k = rnd.random(); n0, n1 = (rnd.uniform(20, 60), rnd.uniform(0, 60)) if k < 0.2 else (rnd.uniform(50, 1500), rnd.uniform(-20, 8000)) if k < 0.9 else (rnd.uniform(0, 30), rnd.uniform(-10, 30))
    return [c[i] - d[i] * n0 for i in range(3)], [c[i] + d[i] * n1 for i in range(3)], rnd.choice(MASK)

if os.environ.get('INELF'):
    # the part as it stands in a finished ELF (ELF=...): the places keep the new word of the file, 'old' = the word of version 19
    import sys as _s; _s.path.insert(0, ME); from same_elf import Elf as _E; _old = _E('@BO3@/build/patch/zm_all10.elf')
    def part(m, at=AT, work=WORK, cdefs=(), zero=10240, **d):
        W = [(a, struct.unpack('>I', _old.read(a, 4))[0], m.r32(a)) for a in (0x5efca4, 0x191eb4)]; assert all(o != w for a, o, w in W), W; return W, {}, 0
