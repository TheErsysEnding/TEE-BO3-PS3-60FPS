"""t_tall.py [cameras]: my part inside of the finished build with the parts of all others around it (env TALL = ELF): 1. every place, every byte, work memory; 2. whole drawing jobs, lists 19 and 14, both picture blocks, random cameras; 3. the changed job fx_draw"""
import os, sys, json, struct; A = sys.argv[1:]; N = int(A[0]) if A else 20; os.environ['BUILD'] = 'bo3zmt35s'; import talllib as TL; sys.argv = ['x']; from t_spe import *; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout']; import partlive as pl
print('file', TL.TALL, 'my part at %x, %d bytes, work memory %x (bytes in the file: %s)' % (TL.AT, TL.SIZE, TL.WORK, TL.rd(TL.WORK, 16).hex()))
# 1. words and bytes
C = json.load(open(H + 'pc/part/part_marks_nd.json')); p = C['parts']['fxl']; pl.O = H + 'x/'; b, sym = pl.build('tallfxl', p['files'], {'CLW': TL.WORK}, TL.AT); print('bytes of the part the same as built from my sources at this address:', b == TL.rd(TL.AT, len(b)), len(b))
bad = [a for a, o, w in p['places'] if pl.word(int(a, 16), w, sym) != TL.u32(int(a, 16))]; print('places with the right word: %d of %d %s' % (len(p['places']) - len(bad), len(p['places']), bad)); print('old words the same as in the game: %s' % all(struct.unpack('>I', TL.rd0(int(a, 16), 4))[0] == int(o, 16) or a in ('24a86c',) for a, o, w in p['places']))
R = []; TJ = json.load(open(TL.J['config']))['parts']
for n, q in TL.P.items():
    z = TJ[n].get('zero', 0); R += [(int(q['at'], 16), int(q['at'], 16) + q['size'], n)] + ([(int(q['work'], 16), int(q['work'], 16) + z, n + ' work')] if q['work'] and z else [])
R.sort(); print('parts that lie on another one:', [(x[2], y[2]) for x, y in zip(R, R[1:]) if x[1] > y[0]]); print('neighbours of my work memory:', [('%x..%x' % (a, b), n) for a, b, n in R if abs(a - TL.WORK) < 0x800])
W3 = [i for i in range(0, 0x10400, 4) if TL.rd(0xce1900 + i, 4) != TL.rd0(0xce1900 + i, 4)]; M3 = {int(a, 16) - 0xce1900: w for a, o, w in p['places'] if 0xce1900 <= int(a, 16) < 0xcf1d00}; print('changed words in the job fx_draw: %d, of these mine %d, others' % (len(W3), len(set(W3) & set(M3))), ['%x' % (0xce1900 + i) for i in W3 if i not in M3][:20])
# 2. whole jobs
b0, b1 = TL.job(False), TL.job(True); nw = lambda d: sum(d[i:i + 4] != TL.rd0(EXE + i, 4) for i in range(0, len(d), 4)); print('changed words in r_draw_lit: %d of others, %d with mine' % (nw(b0), nw(b1))); pc = TL.rd(TL.AT, TL.SIZE + 15 & ~15); open(H + 'pc.img', 'wb').write(pc[:mkpiece.build()['n']])
if build('otal', b0) or build('ntal', b1, [H + 'pc.img@34000']): sys.exit('compile')
m = Mem(); posb = m.u(0x1967880 + 108) + 16; buf = 0x30000000 + (posb & 0x7fffffff); pos = (2 * m.arr(buf, 3072, '>i2').reshape(-1, 3).astype(float) + 1) / 65535; f = lambda x: [(w, v) for _, w, v in follow2(x)]
AL = [(int(q['at'], 16), TL.rd(int(q['at'], 16), q['size'] + 15 & ~15)) for q in TL.P.values() if 0xd15000 <= int(q['at'], 16) < 0xdc3600]; W0 = AL + [(TL.WORK, bytes(16))]; W = AL + [(TL.WORK, P32(0, posb, (DST - 0x30000000) | 0x80000000, 0))]
for fd in (0x1997400, 0x1a8ac80):
    a, = multi('otal', b0, [dict(fd=fd, put=W0)], m); b, = multi('ntal', b1, [dict(fd=fd, put=W)], m); t = [0] * 4; r = compare(a, b, pos, posb, t); print('block %x list 19: draws %d -> %d, clouds %d, drops inside %d, drawn %d, others the same %d; SPE %.4f -> %.4f ms' % (fd, r[1], r[2], t[0], t[1], t[2], r[0], a.cyc / 3.192e6, b.cyc / 3.192e6))
    a, = multi('otal', b0, [dict(fd=fd, kind=14, put=W0)], m); b, = multi('ntal', b1, [dict(fd=fd, kind=14, put=W)], m); print('block %x list 14: the same commands %s; SPE %.4f -> %.4f ms' % (fd, f(a) == f(b), a.cyc / 3.192e6, b.cyc / 3.192e6))
rng = np.random.default_rng(5); VV = m.u(0x1997400 + 0xda2cc); bv = m.arr(VV, 0x60, '>f4').astype(np.float64); CC = [[(VV, newview(bv, rng, t))] for t in range(N)]; T = [0] * 4
for x, y in zip(multi('otal', b0, [dict(put=c + W0) for c in CC], m), multi('ntal', b1, [dict(put=c + W) for c in CC], m)): compare(x, y, pos, posb, T)
print('%d random cameras: clouds %d, drops inside %d, drawn %d, missing 0, everything else the same' % (N, T[0], T[1], T[2]))
