"""t_all.py: r_draw_lit with the words of order v4, models (second part) AND mine in one program, all code blocks in memory: lists 19 and 14, both picture blocks, random cameras: the same as the program with only the words of the other two, except the clouds"""
import os, sys; exec(open('@BO3@/build/wf2/fx/lit/t_recipe.py', encoding='utf8').read().split("try: B, V")[0]); B, V, info = pl.make(C); ALLV = V['1']; ATF = [a for a, b in B if len(b) == 4956][0]; WKF = int(info['fxl_fxl']['work'], 16)
sys.argv = ['x']; from t_spe import *; mine = {int(p[0], 16) for p in P['fxl_fxl']['places']}; img0 = b''.join(P32(pl.old(0xb81e80 + 4 * i)) for i in range(0x20660 // 4))        # the program of the build (it has the lead's own words already)
def prog(skip):
    d = bytearray(img0); n = 0
    for a, w in ALLV:
        if EXE <= a < EXE + len(d) and not (skip and a in mine): struct.pack_into('>I', d, a - EXE, w); n += 1
    return bytes(d), n
b0, n0 = prog(True); b1, n1 = prog(False); print('words of the other parts in r_draw_lit', n0, 'with mine', n1); pc = [b for a, b in B if a == ATF][0]; open(H + 'pc.img', 'wb').write(pc[:mkpiece.build()['n']])
if build('oall', b0) or build('nall', b1, [H + 'pc.img@34000']): sys.exit('compile')
m = Mem(); posb = m.u(0x1967880 + 108) + 16; buf = 0x30000000 + (posb & 0x7fffffff); pos = (2 * m.arr(buf, 3072, '>i2').reshape(-1, 3).astype(float) + 1) / 65535; BL = [(a, b + bytes(-len(b) % 16)) for a, b in B if a != WKF]; W = BL + [(WKF, P32(0, posb, (DST - 0x30000000) | 0x80000000, 0))]; W0 = BL + [(WKF, bytes(16))]
f = lambda x: [(w, v) for _, w, v in follow2(x)]
for fd in (0x1997400, 0x1a8ac80):
    a, = multi('oall', b0, [dict(fd=fd, put=W0)], m); b, = multi('nall', b1, [dict(fd=fd, put=W)], m); t = [0] * 4; r = compare(a, b, pos, posb, t); print('block %x list 19: draws %d -> %d, clouds %d, inside %d, drawn %d, others the same %d; SPE %.4f -> %.4f ms' % (fd, r[1], r[2], t[0], t[1], t[2], r[0], a.cyc / 3.192e6, b.cyc / 3.192e6))
    a, = multi('oall', b0, [dict(fd=fd, kind=14, put=W0)], m); b, = multi('nall', b1, [dict(fd=fd, kind=14, put=W)], m); print('block %x list 14: the same commands %s; SPE %.4f -> %.4f ms' % (fd, f(a) == f(b), a.cyc / 3.192e6, b.cyc / 3.192e6))
rng = np.random.default_rng(3); VV = m.u(0x1997400 + 0xda2cc); bv = m.arr(VV, 0x60, '>f4').astype(np.float64); CC = [[(VV, newview(bv, rng, t))] for t in range(20)]; T = [0] * 4
for x, y in zip(multi('oall', b0, [dict(put=c + W0) for c in CC], m), multi('nall', b1, [dict(put=c + W) for c in CC], m)): compare(x, y, pos, posb, T)
print('20 random cameras: clouds %d, drops inside %d, drawn %d, missing 0, everything else the same' % (T[0], T[1], T[2]))
