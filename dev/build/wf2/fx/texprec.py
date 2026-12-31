"""texprec.py [test]: HOW EXACTLY DOES THE CHIP HAND OUT THE BYTES OF AN 8 BIT PICTURE?  (for post: depth buffer read directly; for sim, fpopt: is 'k / 255 with 32 bits' right?)
To be started in the paused game (freeze.py 0).  The program of step 23 (copy of the depth, c31fcf40, a picture with 32 bit floats) reads the depth buffer as an 8 bit picture.  Its second instruction is changed for a moment
into 'MOV R0, R0.w END' (then .x, .y): so the copy ca0000 holds exactly the number that the chip got for the byte.  Two bands of 40 lines of copy and depth buffer are read, everything is put back (the soft edges are wrong for about 10 s).
Only 4 words of the chip's memory change; the word with the END mark is written first and put back last, so no half written state runs into the numbers behind it.  Result: table byte -> number, x/texprec.pkl
test: on the PC with the recorded picture frame1 and three made-up chips."""
import sys, struct, re, time, pickle; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/fx', '@BO3@/src']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numpy as np; from asm import asm
P = 0xc31fcf40; TEX0 = struct.unpack('>4I', asm('TEX R0.xyw, f[TEX0] tex0\nMOV R0, R0')[0][:16]); BANDS = (330, 600); N = 40; H = '@BO3@/build/wf2/fx/x/'
MV = {c: struct.unpack('>4I', asm('MOV R0, R0.%s' % c)[0]) for c in 'wxy'}; BYTE = {'w': 24, 'x': 16, 'y': 8}
def rng(): return [(0xc0ca0000 + 0x1000 * b, 0x1000 * N) for b in BANDS] + [(0xc1260000 + 0x1400 * b, 0x1400 * N) for b in BANDS]
def look(c, D):
    """D = 4 blocks -> {byte: numbers}"""
    v = np.concatenate([np.frombuffer(D[i], '>f4').reshape(N, 1024)[:, :960].ravel() for i in (0, 1)]).astype(np.float32); z = np.concatenate([np.frombuffer(D[i], '>u4').reshape(N, 1280)[:, :960].ravel() for i in (2, 3)]) >> BYTE[c] & 255; T = {}
    for k in np.unique(z): u, n = np.unique(v[z == k], return_counts=True); T[int(k)] = [(float(x), int(m)) for x, m in sorted(zip(u, n), key=lambda q: -q[1])[:4]]
    return T
def report(R):
    k = np.arange(256); ex = (k / 255.).astype(np.float32); half = (k / 255.).astype(np.float16).astype(np.float32); cut = np.where(k > 0, np.floor(k / 255. / 2. ** (np.floor(np.log2(np.maximum(k, 1) / 255.)) - 10)) * 2. ** (np.floor(np.log2(np.maximum(k, 1) / 255.)) - 10), 0)
    for c, T in R.items():
        amb = {b: q for b, q in T.items() if len(q) > 1 and q[1][1] > 20}; e = {b: q[0][0] - b / 255. for b, q in T.items()}; w = max(e, key=lambda b: abs(e[b])); one = {b: q[0][0] for b, q in T.items()}
        print('component %s: %d different bytes seen, %d of them with more than one number %s' % (c, len(T), len(amb), list(amb.items())[:2])); print('   largest error against k / 255: %.3g (byte %d -> %.9g); times 255 = %.4f steps' % (e[w], w, one[w], e[w] * 255))
        for n, t in (('k / 255 in 32 bits', ex), ('k / 255 rounded to a half float', half), ('k / 255 cut off to a half float', cut), ('k / 256', k / 256.), ('k * 257 / 65536', k * 257 / 65536.)): print('   equal to %-32s %3d of %d, within 2^-20: %d' % (n, sum(np.float32(one[b]) == np.float32(t[b]) for b in one), len(one), sum(abs(one[b] - float(t[b])) < 2. ** -20 for b in one)))
        print('   examples', [(b, '%.9g' % one[b], '%+.2g' % e[b]) for b in sorted(one)[:: max(1, len(one) // 8)]])
if __name__ == '__main__':
    R = {}
    if A[:1] == ['test']:
        import mmap; f = open('@BO3@/logs/snap/frame1/frame.cmd', 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); o = 64; T = {}
        while o + 8 <= len(m):
            a, n = struct.unpack_from('>II', m, o); T[a] = (n, o + 8); o += 8 + n
        def rd(a, n):
            for b, (l, q) in T.items():
                if b <= a and a + n <= b + l: return bytes(m[q + a - b:q + a - b + n])
            raise KeyError(hex(a))
        for nm, g in (('exact', lambda k: (k / 255.).astype(np.float32)), ('half', lambda k: (k / 255.).astype(np.float16).astype(np.float32)), ('noise', lambda k: (k / 255. + np.random.default_rng(1).normal(0, 1e-5, k.shape)).astype(np.float32))):
            print('== made-up chip:', nm); R = {}
            for c in 'wxy':
                D = [rd(a, n) for a, n in rng()[2:]]; C = [g((np.frombuffer(d, '>u4').reshape(N, 1280) >> BYTE[c] & 255)[:, :1024]).astype('>f4').tobytes() for d in D]; R[c] = look(c, C + D)
            report(R)
        sys.exit()
    from ps3 import ftp, get, T as TT; from remote import send; f = ftp()
    def words(t): return {int(q[1], 16): [int(z, 16) for z in q[2].split()] for q in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', t)}
    def r8(): w = words(send(f, 'r32 %x 4; r32 %x 4' % (P, P + 16), 10, 1)); return tuple(w[P][:4]), tuple(w[P + 16][:4])
    a, old = r8(); print('program at %x:' % P, ' '.join('%08x' % x for x in a), '|', ' '.join('%08x' % x for x in old)); assert a == TEX0, 'another program stands there, nothing done'; assert not old[0] >> 16 & 1 and old not in MV.values(), 'the second instruction is not the expected one, nothing done'
    try:
        for c in 'wxy':
            w = MV[c]; s = '; '.join('w32 %x %08x' % (P + 16 + 4 * i, w[i]) for i in (0, 1, 2, 3)); q = rng(); t = send(f, s + '; wait 500; snap ' + ' '.join('%x %x' % r for r in q), 60, 1.5, 2); assert 'snap ok' in t, t[-300:]
            d = get(f, TT + 'tee_dump.bin'); D = []; j = 64
            for x, n in q: assert struct.unpack_from('>II', d, j) == (x, n), 'another order'; D.append(d[j + 8:j + 8 + n]); j += 8 + n
            R[c] = look(c, D); print('component', c, 'read')
    finally:
        print(send(f, '; '.join('w32 %x %08x' % (P + 16 + 4 * i, old[i]) for i in (1, 2, 3, 0)) + '; wait 300; r32 %x 4; where' % (P + 16), 15, 1.5).strip()[-200:]); b = r8(); print('put back:', b == (a, old)); f.quit()
    pickle.dump(R, open(H + 'texprec.pkl', 'wb')); report(R)
