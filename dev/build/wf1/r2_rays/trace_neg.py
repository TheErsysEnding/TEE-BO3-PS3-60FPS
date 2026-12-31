"""trace.py snap client|server number seed: like trand.py, but at a random instruction of the new code "another thread" does something to the tables (complete writes as the code itself does them): empties and refills the lists, changes the entry of the kind,
holds the lock, leaves an entry half written. The answer must stay the one of the old program"""
import sys, random; A0 = sys.argv[1:]; sys.argv = [sys.argv[0], A0[0], A0[1], '0', A0[3], 'fig']
exec(open('@BO3@/build/wf1/r2_rays/trand.py', encoding='utf8').read().split('bad = hits = n0')[0].split('stk = lim')[0])
N = int(A0[2]); w = K[0][1]; f0, f1 = S['fig:fg_test'], S['fig:fg_test'] + 0x700; b0 = S['fig:balls']; KI = w + 768; LI = KI + 40 * 128; GR = LI + 16 * 80; hm = S['fig:hit_m']; PC = list(range(f0, f1, 4)) + list(range(b0, b0 + 0x470, 4)) + 3 * list(range(hm, hm + 0xc0, 4)) + 40 * [0x630ba8, 0x63028c, 0x640050]; u = lambda a: m.r32(a)
import collections; cnt = collections.Counter(); done = [0]
src = open('@BO3@/build/wf1/r2_rays/t/fig.s').read()
def flush(mm):
    g = u(w + 4); m.w32(w + 4, g + 1)
    for j in range(40): m.w32(KI + 128 * j, (u(KI + 128 * j) + 2) & 0xffffffff); m.write(KI + 128 * j + 52, b'\0'); m.write(w + 128 + 2 * j, b'\0\0')
    m.w32(w + 8, 0, 0)
    if rnd.random() < 0.7:                                                     # and filled again with something else at once
        for j in range(16):
            for q in range(4): m.write(LI + 80 * j + 20 * q, struct.pack('>8H', *[32 * rnd.randrange(60) for _ in range(8)]) + struct.pack('>I', GR + 128 * rnd.randrange(24)))
        gg = [m.read(GR + 128 * q, 128) for q in range(24)]; rnd.shuffle(gg)
        for q in range(24): m.write(GR + 128 * q, gg[q])
    m.w32(w + 4, g + 2)
def swap(mm):                                                                  # entries of the kinds change places
    ks = [m.read(KI + 128 * j, 128) for j in range(40)]; o = list(range(40)); rnd.shuffle(o)
    for j in range(40): m.write(KI + 128 * j, struct.pack('>I', (u(KI + 128 * j) + 2) & 0xffffffff) + ks[o[j]][4:])
def half(mm): j = rnd.randrange(40); [m.w32(KI + 128 * j, u(KI + 128 * j) | 1) for j in range(40)]
def lock(mm): m.w32(w, 1)
def hints(mm): m.write(w + 256, bytes(rnd.randrange(40) for _ in range(512)))
def drop(mm): m.write(w + 128, bytes(80)); [m.write(KI + 128 * j, struct.pack('>I', (u(KI + 128 * j) + 2) & 0xffffffff) + bytes(124)) for j in range(40)]
ACT = [flush, swap, half, lock, hints, drop]
hm = S['fig:hit_m']; c_ = m.r32(hm, 60); i_ = c_.index(0x7c004800); assert c_[i_ + 1] >> 16 == 0x4082; m.w32(hm + 4 * i_ + 4, 0x60000000); m.keep(); PC = [0x630ba8, 0x640050, hm + 8, hm + 16]; ACT = [flush]; rnd.choice = (lambda f: lambda x: f(x))(rnd.choice)
bad = stk = lim = 0; t0 = time.time(); hit = 0
for i in range(N):
    s, e, mk = ray(); x = one(s, e, mk, 0); a = out(x); m.reset(); pc = rnd.choice(PC); act = rnd.choice(ACT); nth = rnd.choice((1, 1, 2, 3)); c = [0]
    def h(mm):
        c[0] += 1
        if c[0] == nth: act(mm); cnt[act.__name__] += 1
        return 'original'
    pre = act in (lock, hints) and rnd.random() < 0.5                          # sometimes already in front of the ray (inside of a handler, so that reset() takes it back)
    if pre: m.hook(FN, py=lambda mm: act(mm) or 'original', args=0)
    m.hook(pc, py=h, args=0)
    x = one(s, e, mk, 1); b = out(x); m.unhook(pc); pre and m.unhook(FN)
    if a != b and a[:3] == b[:3]:
        dw = {q & ~3 for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)}; rd = lambda M, q: int.from_bytes(bytes(M.get(q + i, m.read(q + i, 1)[0]) for i in range(4)), 'big')
        if all(rd(a[3], q) >> 21 == rd(b[3], q) >> 21 == 0xd0000000 >> 21 for q in dw): b = a; stk += 1
    m.reset(); lim += a[0] != 'ret'
    if a != b:
        bad += 1
        if bad < 8: print('DIFFERENT', i, 'at %x (fg+%x)' % (pc, pc - f0), act.__name__, nth, a[:2], b[:2], m.where(x)[:120] if x.stop != 'ret' else '', 'answer same' if a[2] == b[2] else (a[2].hex(' ', 4), b[2].hex(' ', 4)))
print('%s %s: %d rays, %d DIFFERENT, %d did not end; done in the middle: %s; %.0f s' % (snap, side, N, bad, lim, dict(cnt), time.time() - t0)); m.close()
