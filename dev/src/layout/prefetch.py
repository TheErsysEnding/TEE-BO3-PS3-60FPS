"""Hints (dcbt) that fetch data before the program needs them, written INSIDE the functions of the game: no extra jump, no copied function, nothing gets longer.

The compiler left a nop behind many calls. One nop is taken out, the hint goes in at its place, the instructions between the two places move by one word and the branches get
their new distance. Every function keeps its address and its length.

prefetch.py recipe list.json out.json [in.elf]     list in the plan format ("insert": [[address, [words], why], ...])  ->  recipe WITHOUT any game code (only addresses, moves, our own words)
prefetch.py apply in.elf out.elf recipe.json       does it (needs nothing but the recipe) and compares the checksums
prefetch.py check in.elf out.elf recipe.json       second way: walks old and new functions side by side
prefetch.py find out.json [dcbt]                   finds and rates the places again. Needs the analysis modules and sample caches in build/wf1/prefetch and the replay interpreter there (about 10 minutes)

Never touched (fixed points): function descriptors, targets of jump tables, targets of branches from outside of the function (also from our own code), addresses that stand as a word in the
data, places that the patch has changed, everything that is no code. The base program has no exception tables (checked), so no other table knows places inside of functions.
Hints that need more words than there are free nops between two fixed points are refused."""
import sys, struct, bisect, collections, json, zlib
import numpy as np
B = 0x10000; NOP = 0x60000000; T0, T1 = 0x10200, 0xa39a34; HERE = '@BO3@/'; BASE = HERE + 'build/patch/zm_all10.elf'; ORIG = HERE + 'input/EBOOT.elf'; LAB = HERE + 'build/wf1/prefetch/'
TEXTEND = 0x10000 + 0xdba620                                                      # end of the first segment (our own code lies at its end); there file offset = address - 0x10000
OPD = (0xdd40d0, 0xdd40d0 + 0x15d90); DATA = (0xdd0000, 0xdc0000, 0x763dc)          # function descriptors; data segment: address, file offset, length
s26 = lambda w: ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000
s16 = lambda w: ((w & 0xfffc) ^ 0x8000) - 0x8000
def to(a, w):
    """target of a direct relative branch, None = it is none"""
    op = w >> 26
    return None if w & 2 else a + s26(w) if op == 18 else a + s16(w) if op == 16 else None
def turn(w, d):
    """the same branch with another distance"""
    if w >> 26 == 18: assert -0x2000000 <= d < 0x2000000; return w & ~0x3fffffc | d & 0x3fffffc
    assert -0x8000 <= d < 0x8000, 'conditional branch gets too long'; return w & ~0xfffc | d & 0xfffc
def harmless(w):
    """hint words that are allowed: dcbt/dcbtst, and arithmetic that only writes a register (that this register is dead must be proved by the one who makes the list)"""
    op, x = w >> 26, w >> 1 & 0x3ff
    return op == 31 and x in (278, 246) or op in (14, 15, 21, 30) and not (op in (21, 30) and w & 1) or op == 31 and x in (266, 922) and not w & 1 or op == 7
class InPlace:
    def __init__(s, elf=BASE, orig=ORIG, G=None):
        if G is None: sys.path.insert(0, HERE + 'src/layout'); import cfg; cfg.CACHE = LAB; G = cfg.CFG(elf)
        f = open(elf, 'rb').read(); s.W = np.frombuffer(f, '>u4', (TEXTEND - B) // 4).astype(np.int64); o = np.frombuffer(open(orig, 'rb').read(), '>u4', (T1 - B) // 4).astype(np.int64); a = np.arange(len(s.W), dtype=np.int64) * 4 + B
        s.patched = set((a[:len(o)][s.W[:len(o)] != o]).tolist()); fix = set(s.patched) | {x + 4 for x in s.patched}
        for i in range(*OPD, 8): fix.add(struct.unpack_from('>I', f, i - DATA[0] + DATA[1])[0])
        for t in G.tables: fix |= set(t['targets'])
        D = np.frombuffer(f, '>u4', DATA[2] // 4, DATA[1]).astype(np.int64); R = s.W[(T1 - B) >> 2:(0xdc3600 - B) >> 2]
        for x in (D, R): fix |= set(np.unique(x[(x >= T0) & (x < T1) & (x & 3 == 0)]).tolist())
        s.own = own = np.full(len(s.W), -1, np.int32)                              # function of every code word
        for i in range(len(G.start)):
            if T0 <= G.start[i] < T1: own[(G.start[i] - B) >> 2:(G.end[i] - B) >> 2] = G.owner[i]
        op = s.W >> 26; q = np.flatnonzero(((op == 18) | (op == 16)) & (s.W & 2 == 0) & (((a >= T0) & (a < T1)) | (a >= 0xdc3700))); s.src = collections.defaultdict(list)
        for i in q.tolist():
            t = to(B + 4 * i, int(s.W[i]))
            if T0 <= t < T1:
                if own[i] < 0 or own[i] != own[(t - B) >> 2]: fix.add(t)
                else: s.src[t].append(B + 4 * i)
        s.fix = fix; s.seg = {}; k = (T0 - B) >> 2; end = (T1 - B) >> 2
        while k < end:                                                             # stretches between two fixed points, and their nops
            if own[k] < 0: k += 1; continue
            j = k + 1
            while j < end and own[j] == own[k] and B + 4 * j not in fix: j += 1
            s.seg[B + 4 * k] = (B + 4 * j, [B + 4 * i for i in range(k, j) if s.W[i] == NOP and B + 4 * i not in s.patched]); k = j
        s.keys = sorted(s.seg); s.used = {}; s.ins = collections.defaultdict(list)
    def segment(s, p):
        i = bisect.bisect_right(s.keys, p) - 1; k = s.keys[i]; return k if i >= 0 and k <= p < s.seg[k][0] else None
    def slots(s, p):
        """free nops in reach of place p, nearest first"""
        k = s.segment(p); return [] if k is None or p in s.patched else sorted((x for x in s.seg[k][1] if x not in s.used), key=lambda x: abs(x - p))
    def put(s, p, words):
        """hint in front of the instruction at p (for everybody who comes there); False = no room"""
        assert all(harmless(w) for w in words), 'word not allowed at %x' % p; q = s.slots(p)
        if len(q) < len(words): return False
        for x in q[:len(words)]: s.used[x] = p
        s.ins[p] += list(words); return True
    def recipe(s):
        """{at: ('i', old address) | ('b', old address, target) | ('w', word)} for every word that changes"""
        pos = {}; new = {}; out = {}
        for k in sorted({s.segment(p) for p in s.ins}):
            e = s.seg[k][0]; at = k; wait = []
            for a in range(k, e, 4):
                wait.append(a)
                if s.ins.get(a) or a not in s.used:
                    for x in wait: pos[x] = at                                     # a jump to this instruction goes to its first hint
                    wait = []
                for h in s.ins.get(a, ()): new[at] = ('w', h); at += 4
                if a not in s.used: new[at] = ('i', a); at += 4
            assert at == e; pos.update({x: e for x in wait})
        s.pos = pos; s.moved = {v[1]: a for a, v in new.items() if v[0] == 'i'}; w = lambda a: int(s.W[(a - B) >> 2])
        for at, v in new.items():
            if v[0] == 'i': t = to(v[1], w(v[1])); v = v if t is None else ('b', v[1], pos.get(t, t))
            if s.word(at, v) != w(at): out[at] = v
        for t, q in s.src.items():                                                  # branches that stand still, but whose target has moved
            if pos.get(t, t) != t:
                for a in q:
                    if a not in s.moved: out[a] = ('b', a, pos[t])
        assert not set(out) & s.patched; return out
    def word(s, at, v): o = lambda a: int(s.W[(a - B) >> 2]); return v[1] if v[0] == 'w' else o(v[1]) if v[0] == 'i' else turn(o(v[1]), v[2] - at)
def crc(f, L): return zlib.crc32(b''.join(f[a - B:a - B + 4] for a in L))
def pack(I, out):
    """recipe as json: moves in one piece are joined; no word of the game in it"""
    mv = []; br = []; wd = []
    for at in sorted(out):
        v = out[at]
        if v[0] == 'w': wd.append(['%x' % at, '%08x' % v[1]])
        elif v[0] == 'b': br.append(['%x' % at, '%x' % v[1], '%x' % v[2]])
        elif mv and mv[-1][0] + 4 * mv[-1][2] == at and mv[-1][1] + 4 * mv[-1][2] == v[1]: mv[-1][2] += 1
        else: mv.append([at, v[1], 1])
    L = sorted(out); old = b''.join(struct.pack('>I', int(I.W[(a - B) >> 2])) for a in L); new = b''.join(struct.pack('>I', I.word(a, out[a])) for a in L); src = sorted({v[1] for v in out.values() if v[0] != 'w'})
    return dict(what='moves: [to, from, number of words]; branches: [at, instruction taken from, new target]; words: [at, our own word]. Everything is read from the OLD program', moves=[['%x' % a, '%x' % b, n] for a, b, n in mv], branches=br, words=wd,
                crc_old=zlib.crc32(old), crc_new=zlib.crc32(new), crc_src=zlib.crc32(b''.join(struct.pack('>I', int(I.W[(a - B) >> 2])) for a in src)))
def apply(f, J):
    """program (bytes) + recipe -> new program. This is all that the patcher needs"""
    old = bytes(f); f = bytearray(f); h = lambda x: int(x, 16); g = lambda a: struct.unpack_from('>I', old, a - B)[0]; L = []; S = set()
    for at, a, n in J['moves']: at, a = h(at), h(a); f[at - B:at - B + 4 * n] = old[a - B:a - B + 4 * n]; L += range(at, at + 4 * n, 4); S |= set(range(a, a + 4 * n, 4))
    for at, a, t in J['branches']: at, a = h(at), h(a); struct.pack_into('>I', f, at - B, turn(g(a), h(t) - at)); L.append(at); S.add(a)
    for at, w in J['words']: struct.pack_into('>I', f, h(at) - B, h(w)); L.append(h(at))
    L.sort(); assert len(L) == len(set(L)), 'place written twice'; assert crc(old, L) == J['crc_old'] and crc(old, sorted(S)) == J['crc_src'], 'this is another program version: make the recipe again'
    assert crc(f, L) == J['crc_new'], 'wrong result'; return bytes(f)
def check(old, new, J, I=None):
    """second way, knows only the two programs and the block graph: without nops and hints both functions have the same instructions in the same order with the same targets -> (instructions compared, mistakes)"""
    I = I or InPlace(); O = np.frombuffer(old, '>u4', (TEXTEND - B) // 4).astype(np.int64); N = np.frombuffer(new, '>u4', (TEXTEND - B) // 4).astype(np.int64); bad = []; n = 0; ch = np.flatnonzero(O != N); fs = {int(I.own[i]) for i in ch.tolist()}; hint = {int(a, 16) for a, w in J['words']}
    if -1 in fs: return 0, ['change outside of the code']
    if old[TEXTEND - B:] != new[TEXTEND - B:]: bad.append('change behind the text')
    for f in fs:
        A = (np.flatnonzero(I.own == f) * 4 + B).tolist(); x = [a for a in A if O[(a - B) >> 2] != NOP]; y = [a for a in A if a not in hint and N[(a - B) >> 2] != NOP]
        if len(x) != len(y): bad.append('%x: %d and %d instructions' % (A[0], len(x), len(y))); continue
        inv = dict(zip(y, x)); S = set(A); n += len(x)
        def first(t, W, no):                                                        # the first real instruction from t on
            while t in S and (t in no or W[(t - B) >> 2] == NOP): t += 4
            return t
        for a, b in zip(x, y):
            u, v = int(O[(a - B) >> 2]), int(N[(b - B) >> 2]); p, q = to(a, u), to(b, v)
            if a in I.fix and a != b: 
                if not any(z in hint for z in range(a, b, 4)): bad.append('%x: fixed point moved' % a)
            if p is None or q is None: bad += [] if u == v else ['%x: other word' % a]; continue
            if (u ^ v) & (~0x3fffffc if u >> 26 == 18 else ~0xfffc) & 0xffffffff: bad.append('%x: other branch' % a)
            if p in S:
                if q not in S or inv.get(first(q, N, hint), first(q, N, hint)) != first(p, O, ()): bad.append('%x: other target' % a)
            elif p != q: bad.append('%x: other target outside' % a)
    return n, bad
def make(ins, elf=BASE, I=None):
    I = I or InPlace(elf); no = []
    for a, words, *why in ins:
        if not I.put(int(a, 16), [int(w, 16) for w in words]): no.append(a)
    return I, pack(I, I.recipe()), no
if __name__ == '__main__':
    A = sys.argv[1:]
    if len(A) >= 3 and A[0] == 'recipe':
        elf = A[3] if len(A) > 3 else BASE; ins = json.load(open(A[1]))['insert']; I, J, no = make(ins, elf); json.dump(J, open(A[2], 'w', newline='\n')); f = open(elf, 'rb').read(); n, bad = check(f, apply(f, J), J, I)
        print('%d of %d hints have room%s; %d words of our own, %d moves with %d words, %d branches; %d instructions compared, %d wrong %s' % (len(ins) - len(no), len(ins), ' (none for ' + ' '.join(no[:8]) + ')' if no else '', len(J['words']), len(J['moves']), sum(x[2] for x in J['moves']), len(J['branches']), n, len(bad), bad[:4])); sys.exit(bool(bad))
    elif len(A) == 4 and A[0] == 'apply': open(A[2], 'wb').write(apply(open(A[1], 'rb').read(), json.load(open(A[3])))); print('written, checksums agree')
    elif len(A) == 4 and A[0] == 'check': n, bad = check(open(A[1], 'rb').read(), open(A[2], 'rb').read(), json.load(open(A[3])), InPlace(A[1])); print(n, 'instructions compared,', len(bad), 'wrong', bad[:5]); sys.exit(bool(bad))
    elif len(A) >= 2 and A[0] == 'find': import subprocess, os; sys.exit(subprocess.call([sys.executable, 'find.py'] + [os.path.abspath(A[1])] + A[2:], cwd=LAB))
    else: print(__doc__); sys.exit(2)
