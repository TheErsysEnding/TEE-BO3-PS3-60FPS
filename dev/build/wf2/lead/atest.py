"""atest.py make                 PC: which state words of the materials switch the alpha test off although a pixel with alpha 0 changes nothing (blend SRC_ALPHA + INV_SRC_ALPHA or SRC_ALPHA + ONE for colour and alpha, no depth written, WITH depth test: the 2D materials without depth test draw stencil masks with alpha 0, seen by mem; no stencil) -> atest.pkl
   atest.py on fx|all / off     console: bit 800 of these words away = alpha test 'greater than 0' (the decoder 428000: 800 = no test, 1000 = >= 128, none of both = > 0); off = as the game had them
The pixels without effect are then thrown away before the picture memory is read and written.  fx = only materials with effect_simple programs, all = every blended material; a third word 1000 = test >= 128 (visible, only to see whether the words are used at all)"""
import sys, collections, pickle, struct, os; D = '@BO3@/build/wf2/lead/'; A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace')
def make():
    sys.path[:0] = ['@BO3@/build/wf2/fpload', '@BO3@/src']; os.chdir('@BO3@/build/wf2/fpload'); sys.argv = ['x']; import states; from states import Snap, assets, np
    S = Snap('r20c'); AS = {x['pool']: x['name'] for x in assets(S)}; F = np.memmap('@BO3@/logs/snap/frame2/frame.cmd', np.uint8, 'r'); L = {}; e = [int(x) for x in S.words(0x14f2780 + 24 * 6, 6)]; f = set(); q = e[5]; C = collections.Counter()
    while q: f.add(q); q = S.u32(q)
    TS = {}
    def ps(ts, k):
        if (ts, k) not in TS:
            t = S.u32(ts + 12 + 4 * k); TS[ts, k] = [S.u32(t + 8 + 36 * i + 8) for i in range(S.u32(t + 4) & 0xffff)] if t else []
        return TS[ts, k]
    for i in range(e[2]):
        a = e[0] + e[1] * i
        if a in f: continue
        w = [int(x) for x in S.words(a, 10)]
        if not w[6] or not 0x13bc0a0 <= w[6] < 0x13d1860: continue
        ent = S.rd(w[4], 40); n = w[5] >> 24
        for k in range(37):
            if ent[k] == 255: continue
            P = ps(w[6], k)
            if not P: continue
            x = w[9] + 8 * ent[k]; b0, b1 = S.u32(x), S.u32(x + 4); fx = any(AS.get(p, '').startswith('effect_simple') for p in P); bl = b0 & 0x7ff; ba = b0 >> 16 & 0x7ff
            ok = bl in (0x165, 0x125) and ba == bl and b0 >> 11 & 3 == 1 and not b1 & 3 and not b1 >> 6; C['fx' if fx else 'other', 'takes it' if ok else 'stays', '%x' % bl, '%x' % ba, b0 >> 11 & 7, b1 & 1] += 1
            if ok:
                if 0x30000000 <= x < 0x39f00000: C['same in frame2', bytes(F[72 + x - 0x30000000:80 + x - 0x30000000]) == S.rd(x, 8)] += 1
                else: C['not in 30000000', hex(x >> 24)] += 1
                o = L.setdefault(x, [b0, False]); o[1] |= fx
    for k, v in sorted(C.items(), key=str): print(k, v)
    pickle.dump(L, open(D + 'atest.pkl', 'wb')); print(len(L), 'state words,', sum(v[1] for v in L.values()), 'of them effects')
def live(on, kind, mode=0):
    sys.path[:0] = ['@BO3@/src']; L = pickle.load(open(D + 'atest.pkl', 'rb')); from ps3 import ftp, get, T; from remote import send; import ldfile; f = ftp(); X = sorted(L); bad = 0; now = {}
    try:
        i = 0
        while i < len(X):                                                     # neighbouring words together, at most 50 ranges per copy
            R = []
            while i < len(X) and len(R) < 50:
                a = X[i]; e = a + 4; i += 1
                while i < len(X) and X[i] - e < 256: e = X[i] + 4; i += 1
                R.append((a, e - a))
            a = send(f, 'snap ' + ' '.join('%x %x' % r for r in R), 60, 1.5); assert 'snap ok' in a, a[-300:]; d = get(f, T + 'tee_dump.bin'); o = 64
            for x, n in R: assert struct.unpack_from('>II', d, o) == (x, n); now.update((x + k, struct.unpack_from('>I', d, o + 8 + k)[0]) for k in range(0, n, 4)); o += 8 + n
        for x in X:
            if now[x] & ~0x1800 != L[x][0] & ~0x1800: bad += 1
        print(len(X), 'words read,', bad, 'different from the snapshot,', sum(not now[x] & 0x800 for x in X), 'with the test on now'); assert not bad
        B = [(x, struct.pack('>I', L[x][0] & ~0x1800 | mode if on and (kind == 'all' or L[x][1]) else L[x][0])) for x in X]; B = [(x, b) for x, b in B if b != struct.pack('>I', now[x])]; print(ldfile.load(f, B).strip()[-90:] if B else 'nothing to do'); print(len(B), 'words written')
    finally: f.quit()
if __name__ == '__main__': make() if A[0] == 'make' else live(A[0] == 'on', A[1] if len(A) > 1 else 'fx', int(A[2], 16) if len(A) > 2 else 0)
