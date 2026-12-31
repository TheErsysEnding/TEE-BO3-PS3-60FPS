"""tests of the repaired cube stub (cube.bin, built by partlive from part.json): the whole post-processing function 3d5ae0 in the interpreter, then the stub alone with every input changed; deliberate mistakes at the end
python t_cube.py [author]   (author = the same tests with the version of post, shows what it does not notice)"""
import sys, struct, os; AU = 'author' in sys.argv; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src']; sys.argv = ['x']
import ppcrun, random
import json; PJ = json.load(open('@BO3@/build/wf2/attack_post/part.json')); W = 0x2c98000 if AU else int(PJ['work'], 16); AT = 0xd38000 if AU else int(PJ['at'], 16);          # cube is the first part
BIN = open('@BO3@/build/wf2/post/part/cube.bin' if AU else '@BO3@/build/wf2/attack_post/cube.bin', 'rb').read()
if os.environ.get('ELF'): sys.path.insert(0, '@BO3@/build/wf2/attack_post'); import fromelf; AT, W, BIN = fromelf.load(os.environ['ELF'])['cube']; print('cube out of the finished program: code %x, work memory %x' % (AT, W))
CNT = 0xe0b7bc; ST = 0x195b7f0; TB = 79800000
def cmds(b):
    i = 0; L = []; w = struct.unpack('>%dI' % (len(b) // 4), b)
    while i < len(w):
        h = w[i]
        if h & 0xe0000003 == 0x20000000 or h & 3: L.append((h, ())); i += 1; continue
        k = h >> 18 & 2047; L.append((h, w[i + 1:i + 1 + k])); i += 1 + k
    return L
def machine(code=BIN):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); m.map(0x40100000, 0x100000); m.map(W & ~0xfff, 0x2000); m.write(W & ~0xfff, bytes(0x2000)); m.write(AT, code)
    ctx = m.r32(0xa79bd4); m.c = m.r32(ctx + 160); m.w32(m.c + 8, 0x30100000); m.w32(m.c + 4, 0x30180000); m.hook(0xa3b684, ret=0)
    g = m.r32(0x1947d00); m.vp = m.r32(g + 0xda2cc) + 2608 * m.r32(g + 0xda2c4); m.keep(); return m
def patch(m, on=1): m.w32(0x3d488c, 0x48000001 | (AT - 0x3d488c) & 0x3fffffc if on else 0x4800711d)
def picture(m, n=1): m.w32(CNT, m.r32(CNT) + n)
def run(m):
    m.w32(m.c + 8, 0x30100000); p0 = 0x30100000; r = m.call(0x3d5ae0, m.vp); p1 = m.r32(m.c + 8); assert not r.abi, r.abi; return m.read(p0, p1 - p0)
def whole():
    """whole function: same commands except the missing pass"""
    m = machine(); m.option('tb', TB); A = [run(m) for _ in range(3)]; m.reset(); patch(m); res = []
    for q in range(90): picture(m); d = m.r32(W + 12); b = run(m); res.append((m.r32(W + 12) - d, b))
    drawn = ''.join('D' if d else '.' for d, _ in res); a, b = cmds(A[2]), cmds(res[80 if not AU else 5][1])
    # what differs between two pictures of the original: places of corners and indices in the ring buffers
    ring = {x[0] & 0xfffc for x, y in zip(cmds(A[1]), cmds(A[2])) if x != y}; print('methods that differ between two pictures of the ORIGINAL (places in the ring buffers):', ['%x' % x for x in sorted(ring)], 'same number of commands', len(cmds(A[1])) == len(a)); norm = lambda L: [(h, d if h & 0xfffc not in ring else ()) for h, d in L]
    full = [i for i, (d, x) in enumerate(res) if d and norm(cmds(x)) == norm(a)]; a, b = norm(a), norm(b)
    for i, (d, x) in enumerate(res):
        if d and i not in full:
            y = norm(cmds(x)); q = [(k, '%x' % (u[0] & 0xffffffff), u[1][:3], v[1][:3]) for k, (u, v) in enumerate(zip(y, a)) if u != v][:4]; print('  drawn picture', i, 'differs from the third original picture:', len(y), len(a), q)
    import difflib; s = difflib.SequenceMatcher(None, [str(x) for x in a], [str(x) for x in b], autojunk=False); D = [(t, i, j, k, l) for t, i, j, k, l in s.get_opcodes() if t != 'equal']
    print('pictures (D = drawn):', drawn); print('commands of the original', len(a), 'of a picture without the pass', len(b), 'differences:', [(t, j - i, l - k) for t, i, j, k, l in D]); print('drawn pictures with the commands of the original (without the places in the ring buffers):', len(full), 'of', sum(d for d, _ in res))
    miss = [x for t, i, j, k, l in D for x in a[i:j]]; print('missing methods:', sorted({'%x' % (x[0] & 0xfffc) for x in miss})); print('added:', [x for t, i, j, k, l in D for x in b[k:l]]); m.close()
class Stub:
    """the stub alone: hook on the draw function"""
    def __init__(s, code=BIN): s.m = m = machine(code); m.option('tb', TB); m.option('tbstep', 100); m.w32(0x1959528, 3, ); m.hook(0x3db9a8, void=True); m.keep(); s.tb = TB
    def go(s, pics=1, dt=0.02):
        m = s.m; picture(m, pics); s.tb = (s.tb + int(dt * TB)) & (1 << 63) - 1; m.option('tb', s.tb); m.w32(0x1959528, 3); m.w32(0x195952c, 3); d, l = m.r32(W + 12), m.r32(W + 8); r = m.call(AT); assert not r.abi, r.abi
        d = m.r32(W + 12) - d; l = m.r32(W + 8) - l; assert d + l == 1; assert (m.r32(0x1959528), m.r32(0x195952c)) == ((3, 3) if d else (0, 0)); return d
    def settle(s):
        """run until the pass is left out"""
        for q in range(200):
            if not s.go(): return q
        raise SystemExit('never left out')
def inputs():
    s = Stub(); m = s.m; n = s.settle(); print('left out for the first time after', n, 'drawn passes'); bad = []; tests = 0
    seq = ''.join('D' if s.go() else '.' for _ in range(64)); print('then', seq); mat = m.r32(m.r32(0x198714c) + 992); img = m.r32(m.r32(mat + 28) + 12)
    A = [('constant %d +%d' % (n, k), ST + 2048 + 16 * n + k) for n in (34, 35, 36, *range(108, 124)) for k in range(16)] + [('picture +%d' % k, img + k) for k in range(32)] + [('place of the target +%d' % k, 0x1b8e444 + k) for k in range(4)]
    rnd = random.Random(1)
    for name, a in A:
        if a >= img and a < img + 4 and AU: pass
        s.settle(); o = m.read(a, 1)[0]; v = o ^ 1 << rnd.randrange(8); m.write(a, bytes([v])); tests += 1
        if not s.go(): bad.append(name)
        # changed back: has to be drawn again
        while s.go(): pass
        m.write(a, bytes([o])); tests += 1
        if not s.go(): bad.append(name + ' (back)')
    # other material with an equal picture; other picture record with equal contents
    s.settle(); m.write(0x40100000, m.read(mat, 64)); m.w32(m.r32(0x198714c) + 992, 0x40100000); tests += 1; bad += [] if s.go() else ['material']; m.w32(m.r32(0x198714c) + 992, mat); s.settle()
    x = m.r32(mat + 28); m.write(0x40101000, m.read(img, 72)); m.w32(x + 12, 0x40101000); tests += 1; bad += [] if s.go() else ['picture record']; m.w32(x + 12, img)
    print(tests, 'changes of an input, not noticed:', len(bad), bad[:40]); m.close(); return bad
def gaps():
    s = Stub(); m = s.m; s.settle(); out = []
    for name, p, dt in (('two pictures later', 2, .02), ('1000 pictures later', 1000, 5), ('same number, 0.3 s later', 0, .3), ('next picture, 0.3 s later', 1, .3), ('counter smaller', -5, .02), ('counter runs over', None, .02)):
        s.settle()
        if p is None: m.w32(CNT, 0xffffffff); m.w32(W + 368, 0xffffffff); p = 1
        n = s.go(p, dt); q = 0
        if n:
            while s.go(): n += 1
        out.append((name, n))
    print('drawn passes after a gap:', out)
    # two views in every picture with equal inputs, then with different inputs
    s.settle(); d = [s.go(1), s.go(0)] ; d = sum(s.go(k & 1) for k in range(64)); print('two equal views in every picture: drawn', d, 'of 64')
    a = ST + 2048 + 16 * 110; o = m.r32(a); d = 0
    for k in range(64): m.w32(a, o ^ (k & 1) << 5); d += s.go(k & 1)
    print('two different views in every picture: drawn', d, 'of 64'); m.w32(a, o)
    # a slow change (fade): every picture another value; the values come back
    d = 0
    for k in range(64): m.w32(a, o + abs(32 - k)); d += s.go()
    print('fade: drawn', d, 'of 64'); m.w32(a, o); s.settle()
    # switch
    m.w32(W + 4, 1); d = sum(s.go() for _ in range(20)); m.w32(W + 4, 0); print('switch 1: drawn', d, 'of 20')
    # switched off for some pictures (the game draws itself with other inputs), then on with the old inputs
    s.settle(); picture(m, 7); print('switched on again: drawn', s.go(1)); m.close()
def mistakes():
    """instructions of the stub changed so that a check is missing: the test has to find it"""
    w = list(struct.unpack('>%dI' % (len(BIN) // 4), BIN)); ors = [i for i, x in enumerate(w) if x == 0x7d4a0378]; print('comparisons "or 10,10,0" at', ['%x' % (4 * i) for i in ors])
    for i in ors:
        v = list(w); v[i] = 0x60000000; s = Stub(struct.pack('>%dI' % len(v), *v)); m = s.m; s.settle(); mat = m.r32(m.r32(0x198714c) + 992); img = m.r32(m.r32(mat + 28) + 12); bad = 0
        for a in [ST + 2048 + 16 * n for n in (34, 36, 108, 123)] + [img + 4, img + 16]:
            while s.go(): pass
            m.w32(a, m.r32(a) ^ 0x100); bad += not s.go()
        print('  without the one at %x: %d of 6 changes not noticed' % (4 * i, bad)); m.close()
if __name__ == '__main__':
    whole(); inputs()
    if not AU: gaps(); mistakes()
