"""livemarks.py [test SNAP]: where do the marks per draw get lost?  READ ONLY, one look into the running game (about 15 s), to be started while the hooks of part_fxd_live.json are written ('words 1') and the switch 2c9e200 is 0, best in the frozen fire scene.
Prints for every link of the chain what stands in memory: (1) the changed words of the main program, of the job fx_draw and the hook code, (2) byte 15 of the effect surfaces of both picture buffers, (3) numbers z w of constant 0 in the records for the shortener, (4) the materials of the effects in this picture, their marks, and how many triangles must get a shorter program by the marks per draw.
test SNAP: the same with a memory snapshot (nothing is sent)."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct, json, collections; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/fpload', '@BO3@/src']; ROOT = '@BO3@/build/wf2/'
import numpy as np
W4 = lambda b: struct.unpack('>%dI' % (len(b) // 4), b); PLACES = json.load(open(ROOT + 'fx/pd/part/part_fxd_live.json'))['parts']['fxd']['places']; HOOK = open(ROOT + 'fx/pd/part/fxd.bin', 'rb').read()
POOL, NP = 0x13afa40, 2674; RECS = [(0x30000000, 0x42000), (0x380f0000, 0x5a0000)]; FES = (0x1997400, 0x1a8ac80)
def look(read, names):
    R = [(int(p[0], 16), 4) for p in PLACES] + [(0xd3f000, len(HOOK)), (0x2c9e200, 16), (0xe0be58, 4), (0xa789ac, 4), (0xddc8a8, 4), (0x1cc59d0, 48), (0xdc8400, 32), (0x2c96100, 512), (POOL, NP * 16)] + [(a + 0x40000, 0x4000) for a in FES] + RECS
    B = dict(zip(R, read(R))); w = lambda a: W4(B[a, 4])[0]; bad = [(p[0], '%08x' % w(int(p[0], 16)), p[2]) for p in PLACES if ' ' not in p[2] and w(int(p[0], 16)) != int(p[2], 16)]
    print('job words that are NOT the new ones: %d of %d' % (len(bad), len(PLACES) - 2), bad[:3]); print('hooks 3ddf9c %08x  3de0d0 %08x (originals 4182013c a095000a)' % (w(0x3ddf9c), w(0x3de0d0)), '| code at d3f000 as built:', B[0xd3f000, len(HOOK)] == HOOK, '| switch', ' '.join('%08x' % x for x in W4(B[0x2c9e200, 16])))
    print('frame data of the main processor now %x | table entry for effect surfaces %x -> function %x | record of the job fx_draw: %s' % (w(0xe0be58), w(0xa789ac), w(0xddc8a8), ' '.join('%x' % x for x in W4(B[0x1cc59d0, 48])))); print('head of the shortener', ' '.join('%x' % x for x in W4(B[0xdc8400, 32])))
    for a in FES:
        S = np.frombuffer(B[a + 0x40000, 0x4000], '>u4').reshape(-1, 4); k = [i for i in range(len(S)) if 0 < S[i, 0] < 4000 and S[i, 1] >> 28 == 0xc]; C = collections.Counter('%08x' % S[i, 3] for i in k)
        print('surfaces in the buffer %x: %d, last word (the mark is the lowest byte: 10 / 12 / 30 / 32 and so on):' % (a, len(k)), C.most_common(12))
    P = np.frombuffer(B[POOL, NP * 16], '>u4').reshape(-1, 4); TP = {int(P[i, 1]): (i, names.get(i, '?')) for i in range(NP) if 0x1000000 < P[i, 1] < 0x40000000}; tab = B[0x2c96100, 512]; H = collections.Counter(); Z = collections.Counter()
    for a, n in RECS:
        x = np.frombuffer(B[a, n], '>u4'); x = x[:len(x) // 4 * 4].reshape(-1, 4)
        for i in np.nonzero(x[:, 0] >> 24 == 0xca)[0]:
            t = TP.get(int(x[i, 2]))
            if not t or not t[1].startswith('effect_simple') or i + 2 >= len(x): continue
            mk = x[i + 1]; full = int(x[i, 1]) & 255; key = int(x[i, 2]); H[t[1][19:27], 'complete' if full else 'partial', tuple(j for j in range(12) if int(mk[0]) >> (31 - j) & 1) if not full else 'all', 'table of the shortener %d' % tab[(key >> 7 ^ key >> 17) & 511]] += 1
            if int(mk[0]) >> 31: Z[t[1][19:27], 'complete' if full else 'partial', tuple(round(v, 3) for v in struct.unpack('>4f', x[i + 2].tobytes()))] += 1
    print('records of effect programs:'); [print('   ', v, k) for k, v in sorted(H.items(), key=str)]; print('constant 0 (x, white, one picture, weighed / -1 = no soft edge) in them:'); [print('   ', v, k) for k, v in sorted(Z.items(), key=str)]
def scene(read, names2):
    """which materials the effect surfaces of this picture have, what the marks of the material say, what the marks of the surfaces add: does ANY triangle of this scene get a shorter program by the marks per draw?"""
    a = read([(0xe0be58, 4), (0x1bc9d10, 4), (0x1bc9c40, 4)]); fe, lst, n = (W4(x)[0] for x in a); print('drawing list of the effects %x with %d entries, frame data %x' % (lst, n, fe))
    if not (0x1000000 < lst < 0x3000000 and 0 < n <= 1024 and fe in FES): print('  not as expected, nothing more'); return
    L, SU, TB = read([(lst, 8 * n), (fe + 0x40000, 0x4000), (0x1975580, 0x4000)]); L = np.frombuffer(L, '>u4').reshape(-1, 2); SU = np.frombuffer(SU, '>u4').reshape(-1, 4); TB = np.frombuffer(TB, '>u4'); K = [(int(TB[k & 0xfff]), int(i) & 0xffff) for k, i in L]
    M = sorted({m for m, _ in K if 0x1000000 <= m < 0x40000000 and not m & 3}); MD = {}
    for i in range(0, len(M), 40): MD.update(zip(M[i:i + 40], read([(m, 40) for m in M[i:i + 40]])))
    CR = {m: (W4(d)[8], 32 * (W4(d)[5] >> 4 & 63)) for m, d in MD.items()}; CR = {m: r for m, r in CR.items() if r[1] and 0x30000000 <= r[0] < 0x40000000}; CD = {}; Q = sorted(CR)
    for i in range(0, len(Q), 40): CD.update(zip(Q[i:i + 40], read([CR[m] for m in Q[i:i + 40]])))
    R = {}; tot = [0, 0, 0]
    for m, i in K:
        c = next((CD[m][o + 16:o + 32] for o in range(0, len(CD.get(m, b'')), 32) if W4(CD[m][o:o + 4])[0] == 0x5daffd11), None)
        if c is None or i >= len(SU): continue
        x, y, z, w = struct.unpack('>4f', c); tri, mk = int(SU[i, 0]), int(SU[i, 3]) & 255
        if tri > 4000: continue
        q = R.setdefault(m, [(round(x, 2), y, z, w), 0, 0, 0, 0, collections.Counter()]); one = mk & 0x16 == 0x10 and z != 1 and w == 1; hard = bool(mk & 0x20) and w == 1; q[1] += tri; q[2] += one * tri; q[3] += hard * tri; q[4] += (one or hard) * tri; q[5]['%02x' % mk] += tri; tot[0] += tri; tot[1] += (one or hard) * tri; tot[2] += (w == 1) * tri
    print('triangles %d, of materials with w = 1 (only these take part) %d, WITH A SHORTER PROGRAM BY THE MARKS PER DRAW %d' % (tot[0], tot[2], tot[1])); print('  triangles | second picture falls away | depth falls away | constant 0 of the material (x, white, one, w) | marks of the surfaces: triangles | material')
    for m, q in sorted(R.items(), key=lambda t: -t[1][1]): print('  %5d %5d %5d  %s  %s  %s' % (q[1], q[2], q[3], q[0], dict(q[5]), names2(W4(MD[m])[0])))
if __name__ == '__main__':
    from snapmem import Snap; S0 = Snap('fire'); names = {}; p = np.frombuffer(S0.rd(POOL, NP * 16), '>u4').reshape(-1, 4)
    for i in range(NP):
        if S0.ok(int(p[i, 0]), 40): names[i] = S0.cs(int(p[i, 0]), 40)
    N2 = lambda a: S0.cs(a, 60) if S0.ok(a, 60) else '%x' % a
    if A[:1] == ['test']:
        S = Snap(A[1]); OV = {}                                             # test SNAP file: bytes a simulated job has written, laid over the snapshot
        if len(A) > 2:
            b = open(A[2], 'rb').read(); o = 0
            while o < len(b): a, n = struct.unpack_from('>2I', b, o); OV.update((a + k, b[o + 8 + k]) for k in range(n)); o += 8 + n
        def rd(R):
            O = [bytearray(S.rd(a, n) if S.ok(a, n) else bytes(n)) for a, n in R]
            for (a, n), q in zip(R, O):
                if OV and n < 0x100000:
                    for k in range(n):
                        if a + k in OV: q[k] = OV[a + k]
            return [bytes(q) for q in O]
        look(rd, names); scene(rd, N2)
    else:
        from ps3 import ftp, get, T; from remote import send; f = ftp()
        def read(R):
            tot = sum(n for _, n in R); a = send(f, 'snap ' + ' '.join('%x %x' % r for r in R), 90, 1.5, tot / 4e6); assert 'snap ok' in a, a[-300:]; d = get(f, T + 'tee_dump.bin'); o = []; j = 64
            for x, n in R: assert struct.unpack_from('>II', d, j) == (x, n), 'the answer is not in the expected order'; o.append(d[j + 8:j + 8 + n]); j += 8 + n
            return o
        try:
            look(read, names)
            try: scene(read, N2)
            except Exception as e: print('scene:', repr(e)[:300])
        finally: f.quit()
