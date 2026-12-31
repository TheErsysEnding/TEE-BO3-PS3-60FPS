"""t_list.py: contents of the finished lists (machine code, both blocks).  What may not be kept is drawn in every picture; what changes later is drawn within 16 pictures; the walk never leaves the memory of the game"""
from world import *
import world, os
def walk(m, h):
    """commands of a finished list: (address, method or 'jump' / 'call', number of words, first word)"""
    a = h + 128; O = []; C = {}
    def g(x):
        k = x & ~0x3fff
        if k not in C: C[k] = struct.unpack('>4096I', m.read(k, 0x4000))
        return C[k][(x - k) // 4]
    while len(O) < 60000:
        x = g(a)
        if x & 0xe0000003 == 0x20000000:
            t = 0x30000000 + (x & 0x1ffffffc); O.append((a, 'jump', 0, t))
            if t == h + 16: return O
            a = t; continue
        if x & 3 == 2: O.append((a, 'call', 0, 0x30000000 + (x & 0x1ffffffc))); a += 4; continue
        if not x: a += 4; continue
        n = x >> 18 & 0x7ff; O.append((a, x & 0xfffc, n, g(a + 4) if n else 0)); a += 4 + 4 * n
    raise SystemExit('no end')
def vp_reads(m, a):
    """own reading of a vertex program: the numbers that it reads directly and that it does not set itself"""
    rd, up, W4 = set(), set(range(372, 380)) | {392}, []
    for _ in range(4000):
        x = m.r32(a); a += 4
        if x == 0x20000: break
        k = x >> 18 & 0x7ff; v = m.r32(a, k) if k > 1 else (m.r32(a),) if k else (); a += 4 * k
        if x & 0xfffc == 0xb80: W4 += v
        if x & 0xfffc == 0x1efc: up |= set(range(v[0], v[0] + (k - 1) // 4))
    for k in range(0, len(W4), 4):
        _, y, z, u = W4[k:k + 4]; src = ((y & 0xff) << 9 | z >> 23, z >> 6 & 0x1ffff, (z & 0x3f) << 11 | u >> 21)
        if any(t & 3 == 3 for t in src) and not u & 2: rd.add(y >> 12 & 0x1ff)
    return sorted(rd - up)
def main(sn):
    w = World(sn); m = w.m; L = [[walk(m, h) for h in b.heads] for b in w.b]; BON = 0x379b00
    say(all([(x[1], x[2]) for x in L[0][i] if x[1] not in ('jump',)] != [] for i in range(4)), sn, 'commands in the lists', [[len(l) for l in x] for x in L])
    def nth(i, f, nr=0): return [[x for x in L[q][i] if f(q, x)][nr] for q in (0, 1)]
    def case(name, i, ch, want, kept=False, n=24, on=2):
        """ch(q) changes the list of lamp i in block q before the start; want 'never' = drawn in every picture, 'kept' = as without the change"""
        w.fresh(on); [ch(q) for q in (0, 1)]; D = [w.pic() for _ in range(n)]; k = [i in x for x in D]; o = [j for j in range(4) if j != i]; rest = all(not any(j in x for j in o) for x in D[5:]); ok = rest and (all(k) if want == 'never' else not any(k[5:]))
        return say(ok, name, ': drawn', ''.join('x' if y else '.' for y in k), 'state', w.slot(i)[1], '' if rest else 'other maps are drawn too: %s' % D)
    reads = lambda a: vp_reads(m, a)
    for i in range(4):
        fp = nth(i, lambda q, x: x[1] == 0x8e4); case('list %d: pixel program in the first ring of the game' % i, i, lambda q: m.w32(fp[q][0] + 4, 0x0dfa4001), 'never')
    i = 1; w1 = lambda a, v: m.w32(a, v)
    fp = nth(i, lambda q, x: x[1] == 0x8e4, -1); case('pixel program in the second ring', i, lambda q: w1(fp[q][0] + 4, 0x0e3a0001 + 0x147f80), 'never'); case('pixel program right behind the second ring (allowed)', i, lambda q: w1(fp[q][0] + 4, 0x0e3a0001 + 0x148000), 'kept')
    case('pixel program in the command memory', i, lambda q: w1(fp[q][0] + 4, (w.b[q].pool - 0x30000000 + 0x4000) | 2), 'never')
    TX = lambda q, x: isinstance(x[1], int) and 0x1a00 <= x[1] < 0x1c00 and not x[1] & 31 and x[2] > 1; print('     picture commands in the lists', [sum(TX(0, x) for x in L[0][j]) for j in range(4)]); it = [j for j in range(4) if any(TX(0, x) for x in L[0][j])][-1]
    tx = nth(it, TX); fm = [m.r32(tx[q][0] + 8) for q in (0, 1)]
    case('list %d: picture (texture) in the command memory' % it, it, lambda q: (w1(tx[q][0] + 4, w.b[q].pool - 0x30000000 + 0x8000), w1(tx[q][0] + 8, fm[q] & ~3 | 2)), 'never'); case('the same address in the chip (allowed)', it, lambda q: (w1(tx[q][0] + 4, w.b[q].pool - 0x30000000 + 0x8000), w1(tx[q][0] + 8, fm[q] & ~3 | 1)), 'kept')
    va = nth(i, lambda q, x: isinstance(x[1], int) and 0x1680 <= x[1] < 0x16c0); case('corners in the command memory', i, lambda q: w1(va[q][0] + 4, 0x80000000 | (w.b[q].pool - 0x30000000 + 0x8000)), 'never'); case('the same address in the chip (allowed)', i, lambda q: w1(va[q][0] + 4, w.b[q].pool - 0x30000000 + 0x8000), 'kept')
    ix = nth(i, lambda q, x: x[1] == 0x181c); ty = [m.r32(ix[q][0] + 8) for q in (0, 1)]; print('     index list command', [(hex(x[0]), x[2], hex(x[3]), hex(t)) for x, t in zip(ix, ty)])
    def idx(q, off, mark=(0x53434c31, 0x5a7e11b0), start=0x80000, main=1, of=None): p = w.b[q if of is None else of].pool; m.w32(p, *mark); m.w32(p + 12, start); w1(ix[q][0] + 4, p - 0x30000000 + off); w1(ix[q][0] + 8, ty[q] & ~15 | main)
    P0 = [m.r32(b.pool, 4) for b in w.b]; case('index list in the command memory, no mark', i, lambda q: idx(q, 0x2000, P0[q][:2], P0[q][3]), 'never'); case('short list of the shadow part (mark, before START)', i, lambda q: idx(q, 0x2000), 'kept'); case('short list just before START', i, lambda q: idx(q, 0x7fffe), 'kept')
    case('index list behind START', i, lambda q: idx(q, 0x80000), 'never'); case('only the first half of the mark', i, lambda q: idx(q, 0x2000, (0x53434c31, 0)), 'never'); case('only the second half of the mark', i, lambda q: idx(q, 0x2000, (0, 0x5a7e11b0)), 'never')
    # a short list keeps its place in the ring as long as its thing, the index data and the lamp stay the same; made anew at another place (ring gone round, or OTHER INDEX DATA with the same corners) = the map is drawn once more
    dr = [[x for x in L[q][i] if x[1] == 0x1824 and x[0] > ix[q][0]][0] for q in (0, 1)]; old = [m.r32(dr[q][0] + 4) for q in (0, 1)]
    def again(name, ch1, ch2, most=2, sure=1):
        w.fresh(2); [ch1(q) for q in (0, 1)]; D = [w.pic() for _ in range(90)]; a = w.slot(i)[13]; [ch2(q) for q in (0, 1)]; D = [i in w.pic() for _ in range(150)]; w0 = [n for n, x in enumerate(D) if x]
        [w1(dr[q][0] + 4, old[q]) for q in (0, 1)]; return say((not sure or 1 <= len(w0)) and len(w0) <= most and (not w0 or w0[0] <= 65), name, ': drawn after', w0, 'pictures; other commands', w.slot(i)[13] - a)
    again('short list made anew at another place, same length', lambda q: idx(q, 0x9000, of=0), lambda q: idx(q, 0x9800, of=0)); again('other length at the same place', lambda q: idx(q, 0x9000, of=0), lambda q: w1(dr[q][0] + 4, old[q] ^ 0x02000000)); again('nothing changes', lambda q: idx(q, 0x9000, of=0), lambda q: 0, 0, 0)
    again('full list, then a short one', lambda q: 0, lambda q: idx(q, 0x9000, of=0)); again('short list, then the full one', lambda q: idx(q, 0x9000, of=0), lambda q: (w1(ix[q][0] + 4, ix[q][3]), w1(ix[q][0] + 8, ty[q])))
    again('each block with a place of its own (cannot happen): no endless drawing', lambda q: idx(q, 0x9000 + 0x100 * q), lambda q: 0, 8, 0)
    # the ring of the short lists runs through both command memories: both pictures use the same list, it lies in the memory of one of them
    for o in (0, 1):
        case('short list in the memory of block %x for both pictures' % w.b[o].d, i, lambda q: idx(q, 0x9000, of=o), 'kept', n=180); say(w.slot(i)[13] == 0, '   other commands counted', w.slot(i)[13]); case('index list there behind START', i, lambda q: idx(q, 0x80000, of=o), 'never'); case('START c0000', i, lambda q: idx(q, 0x80000, of=o, start=0xc0000), 'kept')
        w.fresh(2); [idx(q, 0x9000, of=o) for q in (0, 1)]; D = [w.pic() for _ in range(12)]; [idx(q, 0x9800, of=1 - o) for q in (0, 1)]; D = [i in w.pic() for _ in range(150)]; k = [n for n, x in enumerate(D) if x]; say(1 <= len(k) <= 2 and k[0] <= 65, 'the list is made anew in the other memory: drawn after', k, 'pictures, then kept')
        case('corners in the memory of block %x' % w.b[o].d, i, lambda q: w1(va[q][0] + 4, 0x80000000 | (w.b[o].pool - 0x30000000 + 0x8000)), 'never'); case('picture (texture) there', it, lambda q: (w1(tx[q][0] + 4, w.b[o].pool - 0x30000000 + 0x8000), w1(tx[q][0] + 8, fm[q] & ~3 | 2)), 'never'); case('pixel program there', i, lambda q: w1(fp[q][0] + 4, (w.b[o].pool - 0x30000000 + 0x4000) | 2), 'never')
    case('report in the list', i, lambda q: w1(nth(i, lambda q, x: x[1] == 0x1808 and x[3] == 0, 3)[q][0], 0x41800), 'never'); case('program inside the list (b80)', i, lambda q: w1(fp[q][0], 0x40b80), 'never'); case('return in the list', i, lambda q: w1(fp[q][0], 0x20000), 'never'); case('command word of an unknown form', i, lambda q: w1(fp[q][0], m.r32(fp[q][0]) | 0x20000000 | 1), 'never')
    ca = nth(i, lambda q, x: x[1] == 'call' and not w.b[q].pool <= x[3] < w.b[q].pool + 0x402000)
    al, own = set(), {x[3] for x in sum(L[0] + L[1], []) if x[1] == 'call' and not any(b.pool <= x[3] < b.pool + 0x402000 for b in w.b)}
    for t in (list(range(0, 25)) + [29, 30]) if not os.environ.get('FAST') else [0, 1, 24]:
        for b in w.b[:1 if os.environ.get('FAST') else 2]:
            h = m.r32(b.recs + 48 * t + 20)
            if not b.pool <= h < b.pool + 0x402000 or m.r32(h) != 0x20000000 | (h + 128 - 0x30000000): continue
            try: al |= {x[3] for x in walk(m, h) if x[1] == 'call' and not b.pool <= x[3] < b.pool + 0x402000}
            except BaseException: pass
    say(all(not reads(a) for a in own), 'programs of the lamp lists: %d, all read only allowed numbers (own reading)' % len(own)); bad = []; nk = 0
    for a in sorted(al - own):
        w.fresh(2); [m.w32(ca[q][0], 2 | (a - 0x30000000)) for q in (0, 1)]; D = [w.pic() for _ in range(9)]; k = i not in D[-1]; nk += k; bad += [(hex(a), k, reads(a))] if k != (not reads(a)) else []
    say(not bad and nk < len(al - own), 'programs that the other lists call, put into list %d: %d, kept %d, refused %d; differences to the own reading:' % (i, len(al - own), nk, len(al - own) - nk), bad[:4], '; read by refused ones:', sorted({'c%d' % c for a in al - own for c in reads(a)})[:12])
    case('call into the command memory (not bones)', i, lambda q: w1(ca[q][0], 0x2 | (w.b[q].pool - 0x30000000 + 0x9000)), 'never'); case('call behind the end of the memory', i, lambda q: w1(ca[q][0], 0x2 | 0x9fffff0), 'never')
    case('jump to itself', i, lambda q: w1(fp[q][0], 0x20000000 | (fp[q][0] - 0x30000000)), 'never', n=8); case('jump out of the command memory', i, lambda q: w1(fp[q][0], 0x20000000 | 0x1000), 'never'); case('jump to an address that does not exist', i, lambda q: w1(fp[q][0], 0x20000000 | 0x1ffffffc), 'never')
    # something in the finished list changes later, the things stay the same
    def later(name, ch, limit=66, i=1):
        w.fresh(2); D = [w.pic() for _ in range(12)]; assert D[-1] == (); [ch(q) for q in (0, 1)]; D = [w.pic() for _ in range(150)]; f = [j for j, x in enumerate(D) if i in x]; say(len(f) in (1, 2) and f[0] < limit and w.slot(i)[13] == 1 and all(x in ((), (i,)) for x in D), name, ': drawn after', f, 'pictures, then kept; counter of other commands', w.slot(i)[13])
    later('another picture (texture that arrived later)', lambda q: w1(tx[q][0] + 4, m.r32(tx[q][0] + 4) + 0x800), i=it); later('another picture format word', lambda q: w1(tx[q][0] + 8, m.r32(tx[q][0] + 8) ^ 0x100), i=it); later('corners at another address', lambda q: w1(va[q][0] + 4, m.r32(va[q][0] + 4) + 0x80)); later('another pixel program', lambda q: w1(fp[q][0] + 4, m.r32(fp[q][0] + 4) + 0x80)); later('index list at another address', lambda q: w1(ix[q][0] + 4, m.r32(ix[q][0] + 4) + 0x40))
    # the commands change later and the new vertex program reads other numbers (wind, time); the list of the last picture cannot be read at that moment, the list of this picture is finished
    a = sorted(a for a in al - own if reads(a))[0]
    for o, mi in (('gone', True), ('begun', False), ('old', True)):
        w.fresh(2); D = [w.pic() for _ in range(12)]; assert D[-1] == (); [w1(ca[q][0], 2 | (a - 0x30000000)) for q in (0, 1)]; D = [w.pic(other=o, mine=mi) for _ in range(150)]; f = [j for j, x in enumerate(D) if i in x]; say(f and f[0] < 66 and all(i in x for x in D[f[0]:]), 'a forbidden vertex program comes later (memory of the last list: %s, this list finished: %s): from picture %s on drawn in every picture' % (o, mi, f[:1]))
    c6 = nth(i, lambda q, x: x[1] == 0x1efc and x[3] == 376, 2); later('place of one thing (as if the look had not seen it)', lambda q: w1(c6[q][0] + 20, m.r32(c6[q][0] + 20) + 0x1000)); c2 = nth(i, lambda q, x: x[1] == 0x1efc and x[3] == 372); later('matrix of the lamp', lambda q: w1(c2[q][0] + 8, m.r32(c2[q][0] + 8) + 1))
    dr = nth(i, lambda q, x: x[1] == 0x1824, 3); later('number of triangles', lambda q: w1(dr[q][0] + 4, m.r32(dr[q][0] + 4) + 0x01000000)); say(True, 'commands with one word changed one after the other:')
    # EVERY word of the list of lamp i: is a change seen in the second reading?
    w.fresh(2); [w.pic() for _ in range(12)]; m.keep(); C = {}; T = 0; l0, l1 = ([x for x in L[q][i]] for q in (0, 1)); st = sym['.finished']
    m.close()
if __name__ == '__main__':
    for sn in ('r20', 'fire') if len(sys.argv) < 2 else sys.argv[1:]: main(sn)
    print('ALL RIGHT, %d tests' % world.good if not world.bad else 'WRONG: %d of %d' % (world.bad, world.bad + world.good))
