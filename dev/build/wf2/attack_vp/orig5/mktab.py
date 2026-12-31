"""Makes the table for vpregen.c out of our own list of operations (superops.py, order from sched.py) and tests the C code on all programs of the map.
mktab.py [safe|dual|full] [heap]  -> tab_<form>.bin (big endian words) + the test of the C code (compiled on this PC); 'heap' = the original programs instead of the ones converted by version 19 (figures must stay unchanged then)"""
import sys, subprocess, struct, pickle; sys.path.insert(0, '@BO3@/build/wf2/vp'); D = '@BO3@/build/wf2/vp/c/'
from regen import *
FEAT = ['H', 'HZ', 'N', 'T', 'B', 'P', 'F', 'A', 'V', 'D', 'M', 'G', 'GO', 'GL', 'C', 'C1', 'C2', 'CA', 'U', 'U1', 'X', 'XT', 'Z0', 'R1']; COMMON = ('C', 'C1', 'C2', 'CA', 'U', 'U1', 'X', 'XT', 'GO', 'GL', 'Z0')
KIND = {'S': 1, 'K': 2, 'R': 3}
def wsl(cmd): r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/vp/c && export ASAN_OPTIONS=detect_leaks=0; ' + cmd], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(__import__('os').environ, MSYS_NO_PATHCONV='1')); assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-3000:]; return r.stdout + r.stderr
def table(fn, H):
    """H(address, output) -> hash of the formula"""
    fb = lambda fs: sum(1 << FEAT.index(f) for f in fs); E = {}
    for v, a, l in LABEL:
        for x in l.split(','): o, f = x.split(); r = OUT.index(o); f = f.split('+'); E.setdefault((H(a, r), r), (0 if all(q in COMMON for q in f) else KIND[v], fb(f)))
    P = []                                                   # lists
    for v in 'SKR':
        L = order(v, fn); lit = SO.LIT[v]; w = [len(L), len(lit)] + [u32(float(x)) for k in sorted(lit) for x in lit[k]]; assert sorted(lit) == list(range(368, 368 + len(lit)))
        for i, nv, nq, no in L: i.end = 0; assert len(no) < 2; w += [*encode(i), fb(nv) | (FEAT.index(list(no)[0]) + 1 << 24 if no else 0), fb(nq)]
        P.append(w)
    b = bones(); b[0] = assemble('MUL R3, v.t7, c[369].x ; BRB -> 0 bit1=0'); t = texway(14)
    for i in b + t: i.end = 0
    P.append([len(b)] + [x for i in b for x in encode(i)]); P.append([len(t)] + [x for i in t for x in encode(i)])
    h = [x for (k, r), (kind, f) in sorted(E.items(), key=lambda q: q[0][1]) for x in (k >> 32, k & 0xffffffff, kind << 28 | r << 24 | f)]; at = 6 + len(h); T = [len(h) // 3]
    for w in P: T.append(at); at += len(w)
    return T + h + [x for w in P for x in w]
CH = None
def blocks(src):
    """{address: words of the block in its full length}: 'heap' = the programs as the game brings them, 'fire' = after the bone part of version 19 (made by its own C code out of the ones of the heap, compared with the memory copy)"""
    global CH
    P = findall(Mem().snap('fire')); m = Mem().heap()
    if CH is None: CH = {a: list(m.us(a, p[3])) for a, p in sorted(findall(m).items()) if a in P}; assert set(CH) == set(P)
    if src == 'heap': return {a: list(w) for a, w in CH.items()}, P
    sys.path.insert(0, '@BO3@/src/patch'); import mkpatch; K = json.load(open('@BO3@/src/patch/known.json')); t = mkpatch.template() + K + [0]; open(D + 'v19.in', 'wb').write(struct.pack('<%dI' % len(t), *t)); native(CH, 'inh.bin'); wsl('./testq conv inh.bin v19.in outh.bin'); o = open(D + 'outh.bin', 'rb').read(); k = 0; R = {}; f = Mem().snap('fire')
    for a in CH: r, nw = struct.unpack_from('<2I', o, k); R[a] = list(struct.unpack_from('<%dI' % nw, o, k + 8)); k += 8 + 4 * nw; assert r in (0, 1) and list(f.us(a, P[a][3])) == R[a][:P[a][3]], '%x' % a
    return R, P
def cc(): return wsl('gcc -O1 -g -fsanitize=address,undefined -Wall -o test test.c && gcc -O2 -Wall -o testq test.c && echo ok')
def native(R, p): open(D + p, 'wb').write(b''.join(struct.pack('<%dI' % (1 + len(w)), len(w), *w) for w in R.values()))
if __name__ == '__main__':
    fn = next((x for x in sys.argv[1:] if x.rstrip('0123456789') in ('safe', 'dual', 'full')), 'safe'); src = 'heap' if 'heap' in sys.argv else 'fire'; print(cc()); R, P = blocks('fire'); native(R, 'in.bin'); L = wsl('./test hash in.bin').split('\n'); A = list(R); HT = {}
    for l in L:
        q = l.split()
        if len(q) > 1 and q[1] != '-': HT[A[int(q[0])]] = {int(x.split(':')[0]): int(x.split(':')[1], 16) for x in q[1:]}
    T = table(fn, lambda a, r: HT[a][r]); open(D + 'tab_%s.bin' % fn, 'wb').write(struct.pack('>%dI' % len(T), *T)); open(D + 'tab.in', 'wb').write(struct.pack('<%dI' % len(T), *T)); print('table %d words = %d bytes, %d formulas' % (len(T), 4 * len(T), T[0]))
    if src == 'heap': R, _ = blocks('heap'); A = list(R); native(R, 'in.bin')
    print(wsl('./test run in.bin tab.in out.bin')); o = open(D + 'out.bin', 'rb').read(); k = 0; K = Known(P); st = collections.Counter(); bad = 0; save = 0
    for a in A:
        r, nw = struct.unpack_from('<2I', o, k); w = list(struct.unpack_from('<%dI' % nw, o, k + 8)); k += 8 + 4 * nw; v, f = K.feats(a); old = R[a]
        if not r:
            assert w == old, 'changed although left alone'; n = len(P[a][0]); st['left'] += 1
            if v is not None: new = build(v, f, fn); st['left, known, not shorter'] += 1; assert len(new) >= n or len(block(new, 1, TEXL[v])) > nw or src == 'heap', '%x' % a
            else: st['left, ' + f] += 1
            continue
        st['new ' + 'SKR'[(r >> 16) - 1]] += 1; assert v is not None, '%x' % a; new = build(v, f, fn); g = parse_block(lambda x: w[x // 4 - 16] if 0 <= x // 4 - 16 < len(w) else None, 64); assert g is not None, '%x' % a
        want = [text(decode(encode(i))) for i in new]; got = [text(decode(x)) for x in g[0]]
        if want != got or [i.end for i in new] != [x[3] & 1 for x in g[0]]: bad += 1; j = next((j for j in range(min(len(want), len(got))) if want[j] != got[j]), -1); print('%x differs at %d of %d/%d: %s | %s' % (a, j, len(want), len(got), want[j], got[j])) if bad < 5 else 0
        q = {c: struct.pack('>4f', *x) for c, x in TEXL[v].items()}; assert g[1] == {4 * c + j: struct.unpack('>4I', q[c])[j] for c in q for j in range(4)}, 'constants %x' % a
        assert [x for x in g[2] if x[0] in (0x1ff0, 0x1ef8)] == [x for x in P[a][2] if x[0] in (0x1ff0, 0x1ef8)] and w[-1] == 0x20000 and len(w) == len(old) and all(x == 0 for x in w[g[3]:-1])
    print(dict(st)); print('different from the Python version:', bad)
