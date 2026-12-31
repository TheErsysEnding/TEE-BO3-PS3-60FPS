"""tests of p3/small.S: the whole pad function 58c8c0 with random lists of connected pads, old and new; the network status with a running clock"""
import sys, random, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
B, V = build('@BO3@/build/wf1/r2_main/p3/live.json'); nm = {k: v for p in ('r2_np2', 'r2_pdat') for k, v in base.SYM[p].items()}; rnd = random.Random(5); M32 = 0xffffffff; m = mach('fire', 'main', B, []); tot = 0
PL = {a: w for v in V.values() for a, w in v if a in (0x58cb00, 0xdc8244)}; print({'%x' % a: '%08x' % w for a, w in PL.items()}); OLD = {a: m.r32(a) for a in PL}
st = [0] * 7; calls = []; dat = {}; tb = [1000]
def info(m):
    p = m.regs.r[3] & M32; m.write(p, struct.pack('>3I', 7, sum(1 for x in st if x & 1), 0) + b''.join(struct.pack('>I', x) for x in st) + bytes(28 * 2 + 28)); return 0
def data(m):
    i, p = m.regs.r[3] & M32, m.regs.r[4] & M32; calls.append(i)
    if not st[i] & 1: return 0x80121107 - (1 << 32)
    m.write(p, dat[i]); return dat['r', i]
def setp(m): return 0
m.hook(0xa39c94, py=info, args=0, log=False); m.hook(0xa39c74, py=data, args=0, log=False); m.hook(0xa39c54, py=setp, args=0, log=False)
S0 = 0x21185f8; no = nn = 0
for i in range(1500):
    for j in range(7): st[j] = rnd.choice((0, 0, 1, 1, 2, 3))
    for j in range(7): dat[j] = struct.pack('>I', rnd.choice((0, 0, 8, 24))) + bytes(rnd.getrandbits(8) for _ in range(128)); dat['r', j] = rnd.choice((0, 0, 0, 0, -1))
    s0 = bytes(rnd.getrandbits(8) if rnd.random() < .5 else 0 for _ in range(4 * 84)); res = []
    for new in (0, 1):
        m.write(0x58cb00, struct.pack('>I', PL[0x58cb00] if new else OLD[0x58cb00])); m.write(S0, s0); m.write(0x2c96040, bytes(160)); m.w32(0x2118748, 0, 0, 0); m.option('tb', 5000000 + i); calls.clear(); r = m.call(0x58c8c0, check=False); res.append((r.ok, m.read(S0, 4 * 84), [c for c in calls if st[c] & 1])); (no, nn)
        if new: nn += len(calls)
        else: no += len(calls)
    if res[0] != res[1]: tot += 1; print('WRONG', i, st[:4], res[0][0], res[1][0], res[0][2], res[1][2]) if tot < 6 else None
print('pads: 1500 lists,', tot, 'wrong, questions old / new', no, nn)
# network status: real question every 500 ms, answers of the last question between them
q = [0, 0]; c0 = tot
def ask(m): q[0] += 1; q[1] = rnd.getrandbits(3); m.write(m.regs.r[3] & M32, struct.pack('>I', q[1])); return 0
m.hook(0xa3a354, py=ask, args=0, log=False); P = 0x2c9d000
for new, per in ((0, 7980000), (1, 39900000)):
    m.write(0xdc8244, struct.pack('>I', PL[0xdc8244] if new else OLD[0xdc8244])); m.write(0x2c96040, bytes(16)); t = 0xf0000000; last = None; q[0] = 0
    for i in range(3000):
        t += rnd.randrange(1200000, 1700000); m.option('tb', t); n = q[0]; r = m.call(0xdc8220, P, check=False); asked = q[0] - n; due = last is None or ((t - last) & M32) >= per
        ok = r.ok and m.r32(P) == q[1] and r.r3 & M32 == 0
        if asked: last = t & M32 | (0 if new else 1)
        if not ok or bool(asked) != due: tot += 1; print('WRONG np', new, i, asked, due, r) if tot < 9 else None
    print('status', 'new' if new else 'old', 'asked', q[0], 'times in 3000 pictures')
print('ALL', tot, 'wrong'); m.close()
