"""livev.py fn [regs]: do callers of a function read a volatile vector register (or f0, f11-f13, r0, r11, r12) after the call before writing it? (then the new function must not touch it)"""
import sys, struct; F = open('@BO3@/build/patch/zm_t35s.elf', 'rb').read(); h = struct.unpack_from('>Q', F, 32)[0]; S = [struct.unpack_from('>IIQQQQQQ', F, h + 56 * i) for i in range(5)]; t, fl, o, v, q, fs, ms, al = [s for s in S if s[0] == 1 and s[3] <= 0x59a8a8 < s[3] + s[5]][0]
def w(a): return struct.unpack_from('>I', F, o + a - v)[0]
def sx(x, b): return x - (x >> b - 1 << b)
fn = int(sys.argv[1], 16); C = [a for a in range(v & ~3, v + fs - 4, 4) if w(a) >> 26 == 18 and w(a) & 1 and a + sx(w(a) & 0x3fffffc, 26) == fn]
def rw(x):
    """(vector registers read, written)"""
    op = x >> 26; d, a, b, c = x >> 21 & 31, x >> 16 & 31, x >> 11 & 31, x >> 6 & 31
    if op == 4:
        k = x & 63
        if 32 <= k <= 47: return ({a, b} | ({c} if k != 44 else set()), {d})                       # va form
        s = x & 2047
        if s in (780, 844, 908): return set(), {d}                                                 # vspltisb/h/w
        if s in (524, 588, 652, 586, 522, 650, 778, 842, 906, 970, 394, 458, 266, 330, 714): return {b}, {d}
        return {a, b}, {d}
    if op == 31:
        s = x >> 1 & 1023
        if s in (7, 39, 71, 103, 359, 519, 551, 775, 807, 6, 38): return set(), {d}
        if s in (135, 167, 199, 231, 487, 647, 679, 903, 935): return {d}, set()
    return set(), set()
for c in C:
    seen = {}; todo = [(c + 4, frozenset(range(20)))]; hit = {}
    while todo:
        a, L = todo.pop()
        for _ in range(4000):
            if a in seen and L <= seen[a]: break
            seen[a] = seen.get(a, frozenset()) | L; x = w(a); R, W = rw(x)
            for r in R & L: hit.setdefault(r, a)
            L = L - W; op = x >> 26
            if not L: break
            if op == 18:
                if x & 1: L = frozenset()                                                           # next call: volatile registers are lost there
                else: a += sx(x & 0x3fffffc, 26); continue
                break
            if op == 16: todo.append((a + sx(x & 0xfffc, 16), L)); a += 4; continue
            if op == 19 and x >> 1 & 1023 in (16, 528): break
            a += 4
    print('call %x: %s' % (c, 'reads after the call: ' + ', '.join('v%d at %x' % (r, hit[r]) for r in sorted(hit)) if hit else 'no volatile vector register is read after it'))
