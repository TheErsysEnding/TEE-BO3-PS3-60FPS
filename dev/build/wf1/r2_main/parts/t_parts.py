"""unit tests of sys.S, spin.S, lob.S against small models of the rule: time, pads, clock, waits, locks"""
import sys, random; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
CFG = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/wf1/r2_main/live.json'
B, V = build(CFG); nm = {k: v for p in ('r2_sys', 'r2_spin', 'r2_lob') for k, v in base.SYM[p].items()}
KW = 0x2c9d880; rnd = random.Random(7); m = mach('fire', 'main', B, V['2']); M32 = 0xffffffff
S = {k: nm[k] for k in ('act', 'pst', 'tim', 'w0', 'ev', 'cb_real', 'cb_lim', 'sp_fx', 'sp_tr', 'lob')}; print({k: '%x' % v for k, v in S.items()})
tot = 0
def ok(c, *t):
    global tot
    if not c: tot += 1; print('WRONG', *t) if tot < 20 else None
# ---- act: one call when the bytes change or after 100 ms
calls = []; m.hook(0xa39cb4, py=lambda m: calls.append((m.regs.r[3] & M32, m.read(m.regs.r[4] & M32, 2))) or 5, args=0, log=False); m.option('tbstep', 0); P = m.regs.r[1] - 0x4000 & M32 if hasattr(m, 'regs') else 0; P = 0x2c9e000
t = 1 << 33; last = {}; n = c = 0
for i in range(20000):
    t += rnd.choice((1000, 400000, 1300000, 1300000, 3000000)); m.option('tb', t); port = rnd.choice((0, 0, 0, 1, 2, 3, 4)); b = rnd.choice((b'\0\0', b'\0\0', b'\0\0', b'\1\x40', b'\0\xff')); m.write(P, b); calls.clear(); r = m.call(S['act'], port, P, check=False); got = len(calls)
    w = port > 3 or port not in last or last[port][1] != b or ((t | 1) - last[port][0] & M32) >= 7980000
    ok(got == w and (not got or calls[0] == (port, b)), 'act', i, port, b, got, w); c += got; n += 1
    if w and port < 4: last[port] = (t | 1, b)
print('act', n, 'calls,', c, 'went to the system,', tot, 'wrong')
# ---- pst: once per pad list
c0 = tot; calls = []; m.hook(0xa39c54, py=lambda m: calls.append((m.regs.r[3] & M32, m.regs.r[4] & M32)) or (m.regs.r[3] & 3) * 7 - 3, args=0, log=False); last = {}; st = 0; c = 0
for i in range(20000):
    if rnd.random() < .1: st = rnd.choice((0, rnd.getrandbits(32) | 1))
    m.w32(0x2c96050, st); port = rnd.choice((0, 1, 2, 3, 5)); calls.clear(); r = m.call(S['pst'], port, 2, check=False); w = port > 3 or st == 0 or last.get(port) != st; ok(len(calls) == w and (not calls or calls[0] == (port, 2)), 'pst', i, port, st, calls, w); c += len(calls)
    ok((r.regs.r[3] & M32) == ((port & 3) * 7 - 3) & M32, 'pst result', port, hex(r.regs.r[3]))
    if w and port < 4 and st: last[port] = st
print('pst 20000 calls,', c, 'went to the system,', tot - c0, 'wrong')
# ---- tim: a clock with its own phase; the answer may be off by the rounding of the clock only
c0 = tot; ph = [0.37]; asked = [0]
def t145(m):
    asked[0] += 1; x = T[0] / 79.8e6 + ph[0] + 1.7e9; s = int(x); r = m.regs.r; m.w32(r[3] & M32, 0); m.w32((r[3] & M32) + 4, s); m.w32(r[4] & M32, 0); m.w32((r[4] & M32) + 4, int((x - s) * 1e9)); return 0
m.syscall(145, py=t145, args=0, log=False); T = [5 << 32]; near = 0
for i in range(60000):
    T[0] += rnd.choice((100, 3000, 700000, 1300000, 2000000)) if rnd.random() < .9995 else 400000000; m.option('tb', T[0]); r = m.call(S['tim'], 0, check=False); x = T[0] / 79.8e6 + ph[0] + 1.7e9; w = int(x); fr = x - w; g = r.regs.r[3]
    if g != w: near += 1; ok(abs(g - w) == 1 and min(fr, 1 - fr) < 2e-6, 'tim', i, g, w, fr)
print('tim 60000 questions,', asked[0], 'went to the system,', near, 'differ within 2 us of the border,', tot - c0, 'wrong')
# ---- w0, ev: only the harmless case is short
c0 = tot; r13 = m.start(S['w0']).r[13] & M32 if hasattr(m, 'start') else 0
calls = []; hk = lambda n: (lambda m: calls.append(n) or 99)
m.hook(0x61e540, py=hk('old'), args=0, log=False); m.hook(0x5d63a4, py=hk('old'), args=0, log=False); own, main = m.r32(0x246ccdc), m.r32(0x246cc54); print('owner %x main %x r13 %x' % (own, main, r13))
def raw(f, *a):
    """the hooks stand behind the stdu of the original: take the frame away again"""
    calls.clear(); r = m.call(f, *a, check=False); return r
import itertools
cnt = P + 64
for q, mt, ow in itertools.product((0, 1, 1 << 32, (1 << 64) - 1), (0, r13, r13 + 16), (main, own, 0x7777)):
    m.w32(cnt, q >> 32); m.w32(cnt + 4, q & M32); m.w32(KW + 4, mt); m.w32(0x246ccdc, ow); r = raw(S['w0'], cnt); w = q == 0 and mt == r13 and ow != main
    ok((not calls) == w and (not w or r.regs.r[3] == 1), 'w0', hex(q), hex(mt), hex(ow), calls, hex(r.regs.r[3]))
m.w32(0x246ccdc, own)
for man, st in itertools.product((0, 1, 0x1000000), (0, 1, 0x1000000)):
    m.w32(cnt + 4, man); m.w32(cnt + 8, st); r = raw(S['ev'], cnt); w = man != 0 and st != 0; ok((not calls) == w and (not w or r.regs.r[3] == 1), 'ev', man, st, calls)
print('w0 36, ev 9 cases,', tot - c0, 'wrong')
# ---- cb_real, cb_lim
c0 = tot; calls = []; m.hook(0xa3a5b4, py=hk('cb'), args=0, log=False); ids = [0]; m.hook(0x5d7610, py=lambda m: calls.append('id') or ids[0], args=0, log=False); m.write(KW, bytes(8)); t = 9 << 33; m.option('tb', t)
calls.clear(); m.call(S['cb_real'], check=False); ok(calls == ['id', 'cb'] and m.r32(KW + 4) == 0, 'cb_real other thread', calls); ids[0] = 1; calls.clear(); m.call(S['cb_real'], check=False); ok(calls == ['id', 'cb'] and m.r32(KW + 4) == r13, 'cb_real main', calls, hex(m.r32(KW + 4))); calls.clear(); m.call(S['cb_real'], check=False); ok(calls == ['cb'] and m.r32(KW) == (t | 1) & M32, 'cb_real again', calls)
last = (t | 1) & M32
for i in range(20000):
    t += rnd.choice((100, 60000, 300000, 799000, 5000000)); m.option('tb', t); real = rnd.random() < .3; calls.clear(); m.call(S['cb_real' if real else 'cb_lim'], check=False); w = real or ((t | 1) - last & M32) >= 798000; ok(calls == ['cb'] * w, 'cb', i, real, calls); last = (t | 1) & M32 if w else last
m.w32(KW, 0); calls.clear(); m.call(S['cb_lim'], check=False); ok(calls == ['cb'], 'cb first'); print('cb 20000 calls,', tot - c0, 'wrong')
# ---- spins: free at once / free after n looks / never
c0 = tot; calls = []; m.hook(0x5d60e0, py=hk('sleep'), args=0, log=False); L = P + 128
for f, reg, busy, free in ((S['sp_fx'], 29, 6, 7), (S['sp_tr'], 31, 1, 0)):
    for after in (0, 1, 5, 299, 300, 100000):
        n = [0]; m.w32(L, free if after == 0 else busy)
        def look(m, a=after, free=free, n=n):
            n[0] += 1
            if 0 < a < n[0]: m.w32(L, free)
            return 'original'
        calls.clear(); m.hook(f + 8, py=look, args=0, log=False); r = m.call(f, regs={'r%d' % reg: L, 'r30': 7}, check=False); m.unhook(f + 8)
        ok(r.ok and (calls == []) == (after < 300), 'spin', reg, after, calls, n, r.stop)
print('spins,', tot - c0, 'wrong')
# ---- lob: skipped only for the integer switch with value 0
c0 = tot; calls = []; m.hook(0x50feb4, py=hk('text'), args=0, log=False); d = P + 256; old = m.r32(0x1f2c674); print('switch', hex(old), m.read(old, 16).hex())
calls.clear(); m.call(S['lob'], 1, check=False); ok(calls == [], 'lob now', calls)
for ptr, typ, val in itertools.product((0, d), (0, 5, 6, 7), (0, 1, 0x10000)):
    m.write(d, bytes(16)); m.write(d + 6, bytes([typ])); m.w32(d + 8, val); m.w32(0x1f2c674, ptr); calls.clear(); m.call(S['lob'], 1, check=False); w = ptr and typ == 6 and val == 0; ok((calls == []) == bool(w), 'lob', ptr, typ, val, calls)
print('lob 25 cases,', tot - c0, 'wrong')
m.close(); print('ALL', tot, 'wrong')
