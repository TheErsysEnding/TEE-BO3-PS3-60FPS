"""tests of the exchange part (fixp.S) in the interpreter: the game's own functions 3cdba8 (depth copy) and 3d5ae0 (post-processing) draw, the programs in the chip's memory come from the recording frame1.
Without glow the game draws another program (cn): switched with a hook on the question of the game."""
import sys, struct, json, subprocess, random, os; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; DS = D0 + os.environ.get('SUB', ''); sys.path[:0] = [D0 + 'fp', D0, '@BO3@/build/wf2/post', '@BO3@/src/ppc', '@BO3@/src']
import ppcrun, pm, chk, mkpart as mkfix
CNT = 0xe0b7bc; RING = {0x1680, 0x16a0, 0x181c, 0x1824}; J = json.load(open(DS + 'part.json')); NM = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe'
def symbols(p): return {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run([NM, p], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}
SYM = symbols(DS + 'fixp.elf'); AT = SYM['fix_fz']; CODE = open(DS + 'fixp.bin', 'rb').read(); W = 0x2c9b800
P = {n: chk.PROG[n] for n in ('fz', 'cc', 'cn', 'fx')}; HEAD = {'fz': 0x30643ac0, 'cc': 0x30642630, 'cn': 0x30642940, 'fx': 0x3062e300}; ENT = {'fz': 0x13b0e80, 'cc': 0x13b0e10, 'cn': 0x13b0e30, 'fx': 0x13b0a50}; ROW = {n: 16 + 16 * i for i, n in enumerate(('fz', 'cc', 'cn', 'fx'))}
f1 = pm.M('frame1', None); OLD = {n: f1.rd(P[n][0], P[n][1]) for n in P}; NEW = chk.frompart(DS + 'fixp.S'); BASE_ = 0xc31c7000; AREA = f1.rd(BASE_, 0x38000)
class T:
    def __init__(s, code=CODE, sym=SYM, on=True):
        m = s.m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); m.map(0x40100000, 0x100000); m.map(0xc31c0000, 0x50000); m.write(BASE_, AREA); m.map(W & ~0xfff, 0x3000); m.write(W & ~0xfff, bytes(0x3000)); s.at = sym['fix_fz']; m.write(s.at, code); s.sym = sym
        ctx = m.r32(0xa79bd4); s.c = m.r32(ctx + 160); m.w32(s.c + 8, 0x30100000); m.w32(s.c + 4, 0x30180000); m.hook(0xa3b684, ret=0); g = m.r32(0x1947d00); s.vp = m.r32(g + 0xda2cc) + 2608 * m.r32(g + 0xda2c4); s.on(on); m.keep()
    def on(s, on):
        for a, o, n in mkfix.FIXPL: a = int(a, 16); s.m.w32(a, 0x48000001 | (s.sym[n.split()[1]] - a) & 0x3fffffc if on else int(o, 16))
    def run(s, f, *a):
        m = s.m; m.w32(s.c + 8, 0x30100000); r = m.call(f, *a); assert not r.abi, r.abi; p = m.r32(s.c + 8); b = m.read(0x30100000, p - 0x30100000); i = 0; L = []; w = struct.unpack('>%dI' % (len(b) // 4), b)
        while i < len(w):
            h = w[i]
            if h & 0xe0000003 == 0x20000000 or h & 3 or not h: L.append((h, ())); i += 1; continue
            k = h >> 18 & 2047; L.append((h, w[i + 1:i + 1 + k] if h & 0xfffc not in RING else ())); i += 1 + k
        s.n = r.n; return L
    def pic(s, glow=1):
        """one picture: depth copy + post-processing; returns both lists"""
        m = s.m; m.w32(CNT, m.r32(CNT) + 1); a = s.run(0x3cdba8, s.vp, 2); s.nglow(glow); b = s.run(0x3d5ae0, s.vp); return a, b
    def nglow(s, glow):
        if glow: s.m.unhook(0x3d50e4) if s.hk else None; s.hk = 0
    hk = 0
    def stub(s, n): s.m.hook(0x3db9a8, void=True); r = s.m.call(s.sym['fix_' + n]); s.m.unhook(0x3db9a8); assert not r.abi, r.abi; return r.n
    def place(s, n): return s.m.read(P[n][0], P[n][1])
    def head(s, n): return s.m.read(HEAD[n], 16)
    def st(s, n): return s.m.r32(W + ROW[n], 4)
    def what(s, n):
        b = s.place(n); k = NEW[n]
        if b == OLD[n]: return 'game'
        q = bytearray(b[:len(k)]); w = bytearray(k)
        if n == 'fx':
            o1, o2 = struct.unpack('>2H', s.m.read(s.sym['fix_tab'] + 64 * 3 + 56, 4))
            for o in (o1, o2):
                if o: q[o:o + 16] = w[o:o + 16] = bytes(16)
        return 'ours' if bytes(q) == bytes(w) and b[-16:-8] == b'TEEFPROG' else 'other'
def others_same(t):
    b = bytearray(t.m.read(BASE_, len(AREA))); a = bytearray(AREA)
    for n in P: o = P[n][0] - BASE_; b[o:o + P[n][1]] = a[o:o + P[n][1]] = bytes(P[n][1])
    return a == b
def diff(A, B): return [('%x' % x[0], ['%x' % v for v in x[1]], ['%x' % v for v in y[1]]) for x, y in zip(A, B) if x != y] if len(A) == len(B) else 'lengths %d %d' % (len(A), len(B))
def main():
    t0 = T(on=False); t0.pic(); a0 = t0.pic(); n0 = t0.n; t0.m.close(); t = T(); m = t.m; ok = []
    def say(x, good): ok.append(bool(good)); print(('ok    ' if good else 'WRONG ') + x)
    a1 = t.pic(); n1 = t.n; a2 = t.pic(); a2 = t.pic(); n2 = t.n; say('first picture: %s' % {n: (t.what(n), t.head(n)[:4].hex(), t.head(n)[14:].hex()) for n in P}, all(t.what(n) == 'ours' for n in ('fz', 'cc', 'fx')) and t.what('cn') == 'game')
    print('   instructions of 3d5ae0: game', n0, 'exchange', n1, 'later', n2); d = [diff(x, y) for x, y in zip(a0, a2)]; print('   commands that differ:', d)
    say('commands differ only in the control word (registers)', all(not isinstance(q, str) and all(x[0].endswith('1d60') and len(x[1]) == 1 and int(x[1][0], 16) & 0xffffff == int(x[2][0], 16) & 0xffffff for x in q) for q in d))
    t.stub('cn'); say('without glow (stub alone): %s %s' % (t.what('cn'), t.head('cn').hex()), t.what('cn') == 'ours'); say('nothing else written in the area of the programs', others_same(t)); heads = {n: t.head(n) for n in P}
    for n in P: o = bytearray(f1.rd(HEAD[n], 16) or bytes(16)); say('head of %s: only bytes 2, 14, 15 changed (%s -> %s)' % (n, bytes(o).hex(), heads[n].hex()), all(x == y for i, (x, y) in enumerate(zip(o, heads[n])) if i not in (2, 14, 15)))
    # numbers of the picture size
    b = t.place('fx'); o1, o2 = struct.unpack('>2H', m.read(SYM['fix_tab'] + 192 + 56, 4)); num = lambda o: struct.unpack('>4f', b''.join(struct.pack('>I', chk.SW(x)) for x in struct.unpack('>4I', t.place('fx')[o:o + 16])))
    exp = lambda w, h, f: tuple(struct.unpack('>4f', struct.pack('>4f', *(s * struct.unpack('>f', struct.pack('>f', f))[0] * struct.unpack('>f', struct.pack('>f', 1 / z))[0] for s, z in ((1, w), (1, h), (-1, w), (-1, h)))))); close = lambda a, b: all(abs(x - y) <= 1.3e-7 * abs(y) for x, y in zip(a, b))
    say('numbers at 960x720: %s %s; program as built: %s' % (num(o1), num(o2), b[:len(NEW['fx'])] == NEW['fx']), close(num(o1), exp(960, 720, .33)) and close(num(o2), exp(960, 720, 2.)))
    w7300 = 0x195b7f0 + 7300
    for w, h in ((1280, 720), (640, 480), (1920, 1080), (720, 576), (1, 1), (960, 720)): m.w32(w7300, w, h) if 0 else (m.w32(w7300, w), m.w32(w7300 + 4, h)); t.stub('fx'); say('numbers at %dx%d follow' % (w, h), close(num(o1), exp(w, h, .33)) and close(num(o2), exp(w, h, 2.)) and t.what('fx') == 'ours')
    # work memory lost (part loaded again)
    c0 = m.read(BASE_, len(AREA)); m.write(W, bytes(2128)); [t.stub(n) for n in P]; say('work memory cleared: marks recognised, nothing exchanged (%d), programs the same' % m.r32(W + 4), m.r32(W + 4) == 0 and m.read(BASE_, len(AREA)) == c0 and all(t.st(n)[2] == 2 for n in P))
    # switch 1: the saved copies are gone -> must not write zeros
    m.w32(W, 1); [[t.stub(n) for n in P] for _ in range(20)]; say('switch 1 with a cleared copy: nothing written back: %s' % {n: t.what(n) for n in P}, all(t.what(n) == 'ours' for n in P) and m.r32(W + 8) == 0 and all(t.head(n)[14] == 0x7e for n in P))
    m.close(); t = T(); m = t.m; [t.stub(n) for n in P]; seq = []; m.w32(W, 1)
    for q in range(12): [t.stub(n) for n in P]; seq.append(tuple((t.what(n)[0], t.head(n)[2]) for n in P))
    say('switch 1: %s' % seq, all(t.place(n) == OLD[n] for n in P) and all(t.head(n) == m.read(HEAD[n], 2) + bytes([P[n][2] >> 8 & 255]) + t.head(n)[3:14] + b'\0\0' for n in P)); say('  while our program is there never fewer registers than it needs, when the game\'s comes back the count was right 8 draws before', all(r >= chk.static(n, *chk.decode(NEW[n]))[1] for s in seq for n, (w, r) in zip(P, s)) and all(s[3][1] == 7 for s in seq))
    m.w32(W, 0); [t.stub(n) for n in P]; say('switch 0: ours again', all(t.what(n) == 'ours' for n in P)); m.w32(W, 1); [t.stub(n) for n in P]; m.w32(W, 0); [t.stub(n) for n in P]; say('switch 1 and at once 0: ours stays, head right', all(t.what(n) == 'ours' and t.head(n)[14] == 0x7e for n in P) and t.head('fx')[2] == m.r32(SYM['fix_tab'] + 192 + 8) >> 8 & 255)
    # the game loads the programs again (map change)
    for n in P: m.write(P[n][0], OLD[n]); m.write(HEAD[n], struct.pack('>I', P[n][2])); m.write(HEAD[n] + 14, b'\0\0')
    e0 = m.r32(W + 4); [t.stub(n) for n in P]; say('programs loaded again: exchanged again', all(t.what(n) == 'ours' for n in P) and m.r32(W + 4) == e0 + 4)
    # same head place, but a foreign program with the head word of ours (no mark)
    for n in P:
        f = bytes(OLD['cc'][:P[n][1]].ljust(P[n][1], b'\1')) if n != 'cc' else bytes(OLD['fx'][:448]); m.write(P[n][0], f); m.write(HEAD[n], m.read(SYM['fix_tab'] + 64 * list(P).index(n) + 8, 4)); m.write(HEAD[n] + 14, b'\0\0'); [t.stub(n) for _ in range(3)]; say('foreign program with our head word at the place of %s: untouched, state %d' % (n, t.st(n)[2]), t.place(n) == f and t.st(n)[2] & 255 == 3)
        m.write(P[n][0], OLD[n]); m.write(HEAD[n], struct.pack('>I', P[n][2])); same = P[n][2] == m.r32(SYM['fix_tab'] + 64 * list(P).index(n) + 8); m.w32(W + ROW[n] + 8, 3 + (4090 << 8)) if same else None; [t.stub(n) for _ in range(8 if same else 1)]; say('  then the right one comes: exchanged' + (' (same head word: at the next look after 4096 draws)' if same else ''), t.what(n) == 'ours')
    m.close()
    # every kind of wrong program: single bits, pairs of the highest bits, swapped words, tail
    t = T(); m = t.m; rnd = random.Random(5); bad = tests = 0
    for n in P:
        o = OLD[n]
        def trial(b):
            nonlocal bad, tests
            m.write(W, bytes(128)); m.write(P[n][0], bytes(b)); m.write(HEAD[n], struct.pack('>I', P[n][2])); m.write(HEAD[n] + 14, b'\0\0'); t.stub(n); tests += 1; bad += t.place(n) != bytes(b) or t.st(n)[2] != 3
        for k in range(0, len(o), 4): b = bytearray(o); b[k + rnd.randrange(4)] ^= 1 << rnd.randrange(8); trial(b)
        for _ in range(60): b = bytearray(o); x, y = rnd.sample(range(len(o) // 8), 2); b[8 * x] ^= 128; b[8 * y] ^= 128; trial(b)
        for _ in range(60):
            b = bytearray(o); x, y = rnd.sample(range(len(o) // 8), 2); b[8 * x:8 * x + 8], b[8 * y:8 * y + 8] = b[8 * y:8 * y + 8], b[8 * x:8 * x + 8]
            if bytes(b) != o: trial(b)
    say('%d wrong programs (one bit, two highest bits, two words changed places): taken for the right one %d times' % (tests, bad), bad == 0)
    # broken pointers
    for what in ('material 0', 'technique 0', 'entry 0', 'entry not fixed', 'place 0', 'place in main memory', 'place not aligned'):
        m.close(); t = T(); m = t.m; n = 'fx'; mp = 0x1987140; mat = m.r32(mp); ts = m.r32(mat + 24); te = m.r32(ts + 20)
        if what == 'material 0': m.w32(mp, 0)
        if what == 'technique 0': m.w32(ts + 20, 0)
        if what == 'entry 0': m.w32(te + 16, 0)
        if what == 'entry not fixed': m.write(ENT[n] + 15, b'\0')
        if what == 'place 0': m.w32(ENT[n] + 8, 0)
        if what == 'place in main memory': m.w32(ENT[n] + 8, 0x30100000)
        if what == 'place not aligned': m.w32(ENT[n] + 8, P[n][0] + 4)
        t.stub(n); t.stub(n); say('%s: draws, nothing written' % what, t.place(n) == OLD[n])
    m.close(); print('ALL RIGHT' if all(ok) else 'SOMETHING IS WRONG', len(ok), 'tests'); return all(ok)
if __name__ == '__main__': raise SystemExit(0 if main() else 1)
