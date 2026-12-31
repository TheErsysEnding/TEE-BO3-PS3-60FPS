"""base.py: common things of the tests: machine with the snapshot r20c, whole server and main thread pieces, the parts of part.json exactly as partlive.py builds them (with a cache, so that few programs are started)"""
import sys, os, struct, time, collections, json, hashlib, pickle; HERE = '@BO3@/build/wf1/r2_server/job/'; os.environ.setdefault('BUILD', 'bo3zm19s')
sys.path.insert(0, HERE + 'ppc'); import ppcrun, numpy as np
SNAP = '@BO3@/logs/snap/r20c'; BASE = ppcrun.BASE; M32 = 0xffffffff
def machine(elf=None, tls=0x10007060):
    m = ppcrun.Machine(elf or BASE, snap=SNAP, stack=0); m.snapregs = None; m.map(0xe0000000, 0x100000); m.write(0xe0000000, b'\xfb' * 0x100000); m.stack = (0xe0000000, 0xe00ff000); m.write(m.stack[1], bytes(0x1000)); m.tls = tls; m.flush(); return m
def quiet(m, seen):
    """system functions without an answer return 0; remembers their names"""
    for nm, h in m._imp.items():
        if m.hooks[h][0] == ppcrun.HK_STOP: m.hook(h, py=lambda mm, nm=nm: (seen.append((nm, [hex(x) for x in mm.regs.r[3:9]], mm.name(mm.regs.lr))), 0)[1], args=0, name=nm)
    for nr in range(1, 1000):
        if nr not in ppcrun.SYSCALLS or ppcrun.SYSCALLS[nr][1] is None: m.syscall(nr, py=lambda mm, nr=nr: (seen.append((nr, [hex(x) for x in mm.regs.r[3:9]], mm.name(mm.regs.pc))), 0)[1], args=0)
    m.flush()
def server(elf=None, strict=0):
    m = machine(elf, tls=0x100e20f0); m.option('strict', strict); m.stack = (0xd01f5000 - 0x1000, 0xd01f5e40); return m
def mainthread(elf=None, strict=0, ms=25):
    m = machine(elf, tls=0x10007060); m.option('strict', strict); m.stack = (0xd004f000, 0xd0050ad0); last, base = m.r32(0x22c7ba0), m.r32(0x212b0c0); m.option('tb', int((last + base + ms) * 1000 * 79.8)); m.option('tbstep', 80); return m
def runserver(m, **k): return m.call(0x328340, m.r32(0x1744a00 + 2412) + 50, limit=10 ** 9, check=False)
def parts(cfg=HERE + 'part.json', only=None):
    """-> [(address, bytes)], {part: [(address, old, new)]}, symbols: the same bytes that partlive.py makes"""
    keep = sys.argv; sys.argv = ['x', cfg]; sys.path[:0] = ['@BO3@/src']; import partlive; sys.argv = keep
    SYM = {}; orig = partlive.build if not hasattr(partlive, '_orig') else partlive._orig; partlive._orig = orig; partlive.O = HERE
    def build(name, files, defs, at):
        k = hashlib.sha1(repr((name, sorted(defs.items()), at)).encode() + b''.join(open(p if ':' in p else '@BO3@/' + p, 'rb').read() for p in files)).hexdigest(); f = HERE + 'cache_%s.pkl' % name
        if os.path.exists(f):
            q = pickle.load(open(f, 'rb'))
            if q[0] == k: SYM.update(q[2]); return q[1], q[2]
        b, s = orig(name, files, defs, at); s = {x: y for x, y in s.items() if at <= y < at + len(b) + 4}; pickle.dump((k, b, s), open(f, 'wb')); SYM.update(s); return b, s
    partlive.build = build; C = json.load(open(cfg))
    if only: C['parts'] = {k: v for k, v in C['parts'].items() if k in only}; C['variants'] = {'0': [], '1': list(C['parts'])}
    B, V, info = partlive.make(C); P = {n: [(int(a, 16), int(o, 16), 0) for a, o, w in p['places']] for n, p in C['parts'].items()}; N = dict(V[max(V, key=lambda k: len(C['variants'][k]))]); return B, {n: [(a, o, N[a]) for a, o, _ in p] for n, p in P.items()}, SYM
def install(m, B, P=None):
    """puts the code (and, with P, the changed words) into a machine as its start state"""
    for a, b in B:
        if not m.mapped(a) if hasattr(m, 'mapped') else False: m.map(a & ~0xfff, 0x4000)
        m.write(a, b)
    if P:
        for n in P:
            for a, o, w in P[n]: m.w32(a, w)
    m.flush() if hasattr(m, 'flush') else None
def junk(m, seed):
    """other rubbish below the stack pointer: places that change with it only hold rubbish in the old program too"""
    sp = m.stack[1] & ~15; q = np.random.default_rng(seed).integers(0, 256, 0x8000, np.uint8).tobytes(); m.write(sp - 0x8000, q); m.flush()
SHIFT = {'lock': '5ad828 5ad8cc', 'strrel': '', 'find': '6356c4', 'weap': '60684', 'dvar': '621bd0 621dd8', 'jobadd': '61e210 61e3a0', 'pool': '19ff60 1a00c0 19fff0 19f9dc'}
def shift(m, f):
    """the old function runs, but its stack frame lies 0x800 lower and the memory below the stack pointer gets rubbish: what the caller finds there afterwards is something else than normally"""
    def h(mm):
        old = mm.regs; Q = old.copy(); Q.r[1] -= 0x800; Q.pc = f; Q.lr = 0xfffffff0; t = mm.go(Q, 10 ** 8, True, False, over=1); mm.regs = old; old.cr = old.cr & 0x00fff000 | 0x48000284
        for i in range(1, 14): old.f[i] = t.regs.f[i]
        mm.poke((old.r[1] & M32) - 0x200, bytes((i * 37 + f) & 255 for i in range(0x200))); return t.regs.r[3]
    m.hook(f, py=h, args=0)
if __name__ == '__main__':
    m = server(); seen = []; quiet(m, seen); t = time.time(); r = runserver(m); print(m.where(r) if not r.ok else r, '%.2f s' % (time.time() - t)); c = m.changed(); print(len(c), 'places changed', sum(len(x[1]) for x in c))
    m.reset(); r2 = runserver(m); c2 = m.changed(); print('second run the same:', [(a, n) for a, o, n in c] == [(a, n) for a, o, n in c2], r2.n == r.n); print(collections.Counter(x[0] for x in seen).most_common(20)); m.close()
