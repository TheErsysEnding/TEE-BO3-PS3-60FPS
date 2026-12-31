"""offline proof for cmdbench.py: the recorded picture is walked through twice, as it is and with the own list called in place of the small block of the game's start state.
Compared at every draw and clear of the picture: all registers, the vertex program in the chip, all constants. Also: only methods that the game's own lists use, one level of calls."""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
class PMem(Mem):
    def __init__(s, name, over): super().__init__(name); s.over = over
    def u(s, a):
        for x, b in s.over:
            if x <= a and a + 4 <= x + len(b): return struct.unpack_from('>I', b, a - x)[0]
        return super().u(a)
    def b(s, a, n):
        for x, b in s.over:
            if x <= a and a + n <= x + len(b): return b[a - x:a - x + n]
            assert a + n <= x or a >= x + len(b), 'half inside'
        return super().b(a, n)
IGN = {0x1800, 0x1808, 0x1824, 0x181c, 0x1820, 0x1714, 0x1710, 0x17c8, 0x1fd8, 0x100, 0x110, 0x1efc, 0x1e9c, 0x1814, 0x1818, 0x1d94, 0x50}
def trace(m, start, skip=(0, 0)):
    """list of (address, registers, hash of the program, hash of the constants) at every draw / clear outside of the own list"""
    G = np.zeros(2048, np.uint32); vp = np.zeros((512, 4), np.uint32); C = np.zeros((512, 4), np.uint32); cur = 0; ci = 0; out = []; use = collections.Counter(); depth = 0; idle = 0
    for a, me, V in walk(m, start):
        if isinstance(me, str): out.append(('end', a, me)); break
        if me == 0x20001: continue
        non = me >> 16; me &= 0xffff; own = skip[0] <= a < skip[1]
        if own: use[me] += 1
        if me >= 0x2000: continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x >= 0x2000: break
            if x == 0x1e9c: cur = v * 4
            elif 0xb80 <= x < 0xc00: vp[cur // 4, cur % 4] = v; cur += 1; continue
            elif x == 0x1efc: ci = v * 4
            elif 0x1f00 <= x < 0x1f80: C[(ci + (x - 0x1f00) // 4) // 4, (ci + (x - 0x1f00) // 4) % 4] = v; continue
            G[x >> 2] = v
            if (x == 0x1808 and v or x == 0x1d94) and not own:
                e = np.flatnonzero(vp[:, 3] & 1); n = int(e[0]) + 1 if len(e) else 512
                out.append((a, G.copy(), vp[:n].tobytes(), C[:256].tobytes(), C[272:].tobytes()))
    return out, use
def check(B, rec='frame2'):
    m0 = Mem(rec); ring = 0x30011200; call = 0x300112e4; assert m0.u(call) == B.HOME | 2, hex(m0.u(call))
    w = B.build(); lst = struct.pack('>%dI' % len(w), *w); over = [(B.LIST, lst), (call, struct.pack('>I', B.LIST - B.IO | 2)), (B.VTX, B.VDATA), (B.IDX, B.IDATA)]; m1 = PMem(rec, over)
    zero = all(m0.b(x, n) == bytes(n) for x, n in ((B.LIST, B.MEND - B.LIST), (B.TEXA, B.CEND - B.TEXA))); print('scratch memory (main %x..%x, chip %x..%x) is zero in the recording:' % (B.LIST, B.MEND, B.TEXA, B.CEND), zero)
    a, _ = trace(m0, ring); b, use = trace(m1, ring, (B.LIST, B.LEND)); print('draws and clears of the picture:', len(a), len(b), ' end', a[-1], b[-1]); assert len(a) == len(b) and a[-1] == b[-1]
    game = collections.Counter()
    for x, me, V in walk(m0, ring):
        if isinstance(me, str): break
        if me < 0x20000: game[me & 0xffff] += 1
    print('methods in the own list the game does not use in this picture:', ['%x' % k for k in use if k not in game and k != 0x20000]); bad = collections.Counter(); first = {}; vpbad = cbad = 0
    for k, (p, q) in enumerate(zip(a, b)):
        if p[0] == 'end': break
        assert p[0] == q[0]; d = np.flatnonzero(p[1] != q[1]) * 4
        for x in d:
            if int(x) in IGN: continue
            bad[int(x)] += 1; first.setdefault(int(x), (k, '%x' % p[1][x // 4], '%x' % q[1][x // 4]))
        vpbad += p[2] != q[2]; cbad += p[3] != q[3] or p[4] != q[4]
    print('registers that differ at a draw:', {'%x' % k: (v, first[k]) for k, v in sorted(bad.items())} if bad else 'none'); print('draws with another vertex program:', vpbad, ' with other constants (without c[100..10f] hex, which no program reads):', cbad)
    print('own list: %d words, %d commands' % (len(w), sum(use.values())))
    return bad, vpbad, cbad
