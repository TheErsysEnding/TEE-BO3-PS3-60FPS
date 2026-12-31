"""lists.py rec: the command lists of a recorded picture (pieces of 16 KB in the command memory, chained by jumps): head address, pieces, steps and draws in it.
lists(rec) -> [dict(head, end, spans=[(address, bytes)], steps=Counter)]; chunks(m, L, room) = the same list cut into parts like the job sends them (whole commands, at most room bytes, a draw is never cut)"""
import sys; from lib import *
BASE = {'frame2': 0x384d6500, 'frame3': None}
def pool(m, O):
    """start of the command memory: multiple of 16 KB pieces in front of the first list head"""
    A = sorted(d.addr for d in O if isinstance(d, rd.D) and d.step in (12, 16)); return A
def follow(m, a, piece, lo):
    """spans of a list from its first command: [(start, bytes)], reason of the end"""
    S = []; s = a
    while 1:
        w = int(m.arr(a, 1, '>u4')[0])
        if w >> 29 == 1 or w & 3 == 1:
            t = (w & 0x1ffffffc) + 0x30000000; S.append((s, a - s)); 
            if 0 <= t - lo < 0x380000 and t != piece + 0x10 and len(S) < 400: s = a = t; continue
            return S, a, 'jump %x' % t
        if w == 0x20000: S.append((s, a - s)); return S, a, 'return'
        if w & 3 == 2: a += 4; continue
        if w & 0xa0030003: S.append((s, a - s)); return S, a, 'word %08x' % w
        a += 4 + 4 * (w >> 18 & 0x7ff)
        if len(S) > 400: return S, a, 'too long'
def lists(rec):
    m, O = rd.load(rec); L = [d for d in O if isinstance(d, rd.D)]; A = {}
    for d in L: A.setdefault(d.addr, d)
    # heads: word 0 of a piece = jump to itself + 0x80 ; the pieces lie on one grid
    grid = collections.Counter(); ad = sorted(A); w = sorted(d.addr for d in L if d.step in (12, 16)); a0 = (w[0] & ~0xffff) - 0x40000; W = m.arr(a0, 0x380000 // 4, '>u4')
    c = np.nonzero(W == ((a0 + 4 * np.arange(len(W), dtype=np.int64) + 0x80 - 0x30000000) | 0x20000000))[0]; H = [a0 + 4 * int(i) for i in c]
    for h in H: grid[h & 0x3fff] += 1
    g = grid.most_common(1)[0][0]; R = []
    for h in H:
        if h & 0x3fff != g: continue
        S, e, why = follow(m, h + 0x80, h, a0); st = collections.Counter(); n = 0
        for s, b in S:
            i = np.searchsorted(ad, s)
            while i < len(ad) and ad[i] < s + b: st[A[ad[i]].step] += 1; i += 1
        R.append(dict(head=h, end=e, why=why, spans=S, steps=st))
    return m, R, g
def chunks(m, L, room=4096):
    C = []
    for s, b in L['spans']:
        W = m.arr(s, b // 4, '>u4'); i = 0; first = 0; last = 0; n = b // 4
        while i < n:
            w = int(W[i]); j = i
            if w == 0x41714 and i + 8 < n and W[i + 2] == 0x8181c and W[i + 5] == 0x41808 and int(W[i + 7]) & 0x1ffc == 0x1824: j = i + 8 + (int(W[i + 7]) >> 18 & 0x7ff) + 2
            elif w & 0xa0030003: j = i + 1
            else: j = i + 1 + (w >> 18 & 0x7ff)
            if 4 * (j - first) > room: C.append((s + 4 * first, 4 * (i - first))); first = i
            i = j
        if i > first: C.append((s + 4 * first, 4 * (i - first)))
    return C
if __name__ == '__main__':
    m, R, g = lists(sys.argv[1]); print('grid %x, %d heads' % (g, len(R)))
    for L in R:
        if L['steps']: print('%x: %3d pieces %7d bytes, end %x %s, steps %s' % (L['head'], len(L['spans']), sum(b for s, b in L['spans']), L['end'], L['why'], dict(L['steps'])))
