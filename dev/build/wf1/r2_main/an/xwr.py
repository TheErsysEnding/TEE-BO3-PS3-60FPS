"""functions that use the table of the animation nodes (27b38f0) or the table of objects (22ce060 dobj, 231e868 handles): from the constants in the code; prints which of them the steps of the window can reach (without the error functions)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); sys.argv = ['x', '0-1']; from reach import *
def users(lo, hi):
    U = collections.defaultdict(list); reg = {}; cur = None
    for i in range(n):
        w = int(W[i]) & 0xffffffff; o = w >> 26; a = base + 4 * i; s = None
        if o == 15 and not (w >> 16) & 31: reg[(w >> 21) & 31] = (((w & 0xffff) ^ 0x8000) - 0x8000 << 16, a); continue
        ra = (w >> 16) & 31; rd = (w >> 21) & 31; imm = ((w & 0xffff) ^ 0x8000) - 0x8000
        if ra in reg and a - reg[ra][1] < 400:
            v = None
            if o in (12, 13, 14) or 32 <= o <= 55: v = reg[ra][0] + imm
            elif o == 24: v = reg[(w >> 21) & 31][0] + (w & 0xffff) if (w >> 21) & 31 in reg else None
            if v is not None and lo <= v & 0xffffffff < hi: U[start(a)].append((a, v & 0xffffffff, o))
        if o == 24 and rd in reg and a - reg[rd][1] < 400:
            v = reg[rd][0] + (w & 0xffff)
            if lo <= v & 0xffffffff < hi: U[start(a)].append((a, v & 0xffffffff, o))
        if o in (12, 13, 14, 24, 31, 32, 34, 40, 42) and (rd if o != 24 else ra) in reg and o != 15: reg.pop(rd if o != 24 else ra, None)
    return U
if __name__ == '__main__':
    X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); print('nodes:', len(X), ' '.join('%x' % f for f in sorted(X))); print('dobj:', len(D1), ' '.join('%x' % f for f in sorted(D1))); print('handles:', len(D2), ' '.join('%x' % f for f in sorted(D2)))
    T = set(X) | set(D1) | set(D2); STOP = (0x5b0068, 0x246b28, 0x5afa54, 0x5ad748, 0x1bda44, 0x1a9cc4)
    for f in (0x6753ac, 0x6f0ee0, 0x1707b8, 0x4197d0, 0x91d0c, 0x7918c8, 0x14d240, 0x1ca6c0, 0x166718, 0xc8dbc, 0x16b608, 0xf8438, 0xc4e58, 0x1538a0):
        P = {f: None}; q = [f]; ind = 0
        while q:
            x = q.pop(0); ind += I.get(x, 0)
            for y in G.get(x, ()):
                if y not in P and y not in STOP: P[y] = x; q.append(y)
        h = [x for x in P if x in T]; print('%x: %d functions, %d indirect calls, table users: %d %s' % (f, len(P), ind, len(h), ' | '.join(path(P, x)[:110] for x in sorted(h)[:6])))
