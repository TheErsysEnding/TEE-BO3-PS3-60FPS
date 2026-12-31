"""cmpall.py snap words.json[,words2.json] program [modes=0,7] [seeds=1]: whole picture + all drawing jobs with the old and the changed image, main memory at the end compared byte by byte.
mode bits: 1 the program is not loaded again when the same one ran before on this SPE, 2 transfers happen late and in any order (target poisoned until the wait), 4 garbage in the free local store, the stack and the registers at the start of every job"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
IMG = {'r_shaderpatch_ps3': (0xbe8680, 32672), 'r_draw_depth': (0xbc8280, 89856), 'r_draw_lit': (0xb81e80, 132704), 'r_draw_lit_bsp': (0xba2500, 75056), 'r_draw_lit_static_model': (0xbb4a80, 79856)}
def patch(m, W):
    """W: {program: {local store address: word}}, {'mem': {address: bytes}}"""
    for p, q in W.items():
        if p == 'mem':
            for a, b in q.items(): m.write(a, b)
            continue
        for a, w in q.items(): m.write(IMG[p][0] + a - 0x4000, struct.pack('>I', w))
def readwords(fs, prog=None): 
    W = {}
    for f in fs:
        J = json.load(open(f))
        for k, v in J.items(): W.setdefault(prog, {})[int(k, 16)] = int(v[1] if isinstance(v, list) else v, 16)
    return W
def stats(S):
    C = {}
    for j in S.done:
        if S.name(j) in DR: q = C.setdefault(S.name(j), [0] * 7); q[0] += 1; q[1] += j.res[0]; q[2] += j.res[2]; q[3] += j.res[3]; q[4] += j.res[4]; q[5] += j.res[5]; q[6] += j.res[1]
    return C
def one(snap, W=None, mode=0, seed=1, prep=None, after=None, keepmem=True):
    S = DSim(snap); m = S.m
    if W: patch(m, W)
    m.call(SPUOPT, 7); m.keep()
    if mode: m.call(SPUOPT, 16, *[a for a, n in IMG.values()], 0, 0); m.call(SPUOPT, 13, mode, seed, 1)
    if prep: prep(S)
    r = S.picture(); assert r.stop == 'ret', str(r); S.rest(); left = collections.Counter(S.name(j) for j in S.jobs if S.name(j) in DR); assert not left, left
    if after: after(S)
    M = {}
    if keepmem:
        for a, o, n in m.changed(): M[a] = n
    st = stats(S); m.close() if hasattr(m, 'close') else None; return M, st
def pages(M):
    P = {}
    for a, n in M.items():
        i = 0
        while i < len(n): p = (a + i) >> 12; k = min(len(n) - i, 4096 - ((a + i) & 4095)); P.setdefault(p, {})[(a + i) & 4095] = n[i:i + k]; i += k
    return P
def differ(A, B, skip=()):
    """[(address, bytes in A or None, bytes in B or None)] at every word that is not the same; what only one run changed counts too"""
    def flat(M):
        F = {}
        for a, n in M.items():
            for i in range(len(n)): F[a + i] = n[i]
        return F
    FA, FB = flat(A), flat(B); R = sorted({a & ~3 for a in set(FA) ^ set(FB)} | {a & ~3 for a in FA.keys() & FB.keys() if FA[a] != FB[a]}); return [a for a in R if not any(x <= a < y for x, y in skip)]
def groups(L):
    G = []
    for a in L:
        if G and a - G[-1][1] <= 64: G[-1][1] = a; G[-1][2] += 1
        else: G.append([a, a, 1])
    return G
def show(st): return ' '.join('%s %d jobs %.3f ms (wait %.3f, gets %d)' % (n[2:], q[0], q[1] / 3.2e6, q[2] / 3.2e6, q[3]) for n, q in sorted(st.items()))
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); W = readwords(A[1].split(','), A[2]); md = [int(x) for x in O.get('modes', '0,7').split(',')]
    M0, s0 = one(A[0]); print('old, normal   :', show(s0), 'changed bytes', sum(len(x) for x in M0.values()), flush=True); skip = [(0x41000000, 0x41010000)] + [(a, a + n) for a, n in IMG.values()]
    T = lambda L: 'EQUAL' if not L else 'DIFFERENT %d words %s' % (len(L), ['%x..%x' % (a, b) for a, b, _ in groups(L)[:9]])
    for mo in md:
        for sd in range(1, int(O.get('seeds', 1)) + 1):
            if mo: M1, s1 = one(A[0], None, mo, sd); print('mode %d/%d: old here - old normal: %s' % (mo, sd, T(differ(M0, M1, skip)))[:300], flush=True)
            else: M1 = M0
            M, s = one(A[0], W, mo, sd); print('mode %d/%d: NEW - old            : %s | %s' % (mo, sd, T(differ(M1, M, skip)), show(s)), flush=True)
