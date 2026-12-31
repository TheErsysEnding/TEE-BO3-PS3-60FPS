"""quick.py base.elf new.elf map.json: small own check of a layout (the thorough one is verify.py): every copied instruction, every branch, every way in"""
import sys, struct, json; sys.path.insert(0, '@BO3@/src/layout'); from seg import off
s26 = lambda w: ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000; s16 = lambda w: ((w & 0xfffc) ^ 0x8000) - 0x8000
def quick(f, g, J):
    x = lambda s: int(s, 16); lo, hi = map(x, J['room']); wo = lambda a: struct.unpack_from('>I', f, off(f, a))[0]; wn = lambda a: struct.unpack_from('>I', g, off(g, a))[0]
    eq = {}; 
    for a, e, o in J['map']:
        for i in range(0, x(e) - x(a), 4): assert x(a) + i not in eq; eq[x(a) + i] = x(o) + i
    glue = {x(a): k for a, k in J['glue']}; ins = {x(a) for a in J['insert']}; assert not (set(eq) & set(glue) or set(eq) & ins or set(glue) & ins); bad = []; n = 0
    def orig(a, d=0):
        """the old address that the new address a stands for"""
        while a in ins: assert wn(a) >> 26 == 31; a += 4
        if a in eq: return eq[a]
        if a in glue: assert d < 4; return orig(a + s26(wn(a)), d + 1)
        return None if lo <= a < hi else a
    def norm(o):
        """an old place that only jumps on stands for its target (such a jump may be left out in the copy)"""
        for k in range(8):
            if o is None or not 0x10200 <= o < 0xa39a34 or wo(o) >> 26 != 18 or wo(o) & 3: return o
            o += s26(wo(o))
        return o
    same = lambda p, q: p is not None and (p == q or norm(p) == norm(q))
    for a, o in eq.items():
        v, w = wn(a), wo(o); op = w >> 26; n += 1
        if op == 18: ok = v >> 26 == 18 and v & 3 == w & 3 and same(orig(a + s26(v)), o + s26(w)); go = bool(w & 1)
        elif op == 16:
            t, u = orig(a + s16(v)), orig(a + 4)
            if (v ^ w) & 0xffff0003 == 0: ok = same(t, o + s16(w)); go = True
            else:
                bv, bw = v >> 21 & 31, w >> 21 & 31; ok = (v ^ w) & 0x1f0003 == 0 and not w & 1 and same(t, o + 4) and same(u, o + s16(w)) and (bv ^ bw) & ~3 == (8 if bw & 20 == 4 else 2 if bw & 20 == 16 else 99) & ~3; go = False
                if bw & 20 == 16: ok = ok and (bv ^ bw) & 2 == 2
        else: ok = v == w; go = not (op == 19 and (w >> 1 & 0x3ff) in (16, 528) and not w & 1 and (w >> 21 & 20) == 20)
        if ok and go: ok = same(orig(a + 4), o + 4)
        if not ok: bad.append('%x <- %x: %08x %08x' % (a, o, v, w))
    for a, (y, z) in J['old_changed'].items():
        a = x(a); n += 1; v = wn(a)
        if not (wo(a) == x(y) and v == x(z) and v >> 26 == 18 and v & 3 == 0 and lo <= a + s26(v) < hi and same(orig(a + s26(v)), a)): bad.append('way in %x' % a)
    for a, (y, z) in J['opd'].items():
        a = x(a); n += 1
        if not (0xdd40d0 <= a < 0xde9e60 and a & 7 == 0 and wo(a) == x(y) and wn(a) == x(z) and same(orig(x(z)), x(y))): bad.append('function %x' % a)
    for a in range(lo, hi, 4):
        if a not in eq and a not in glue and a not in ins and wn(a) != 0x7fe00008: bad.append('rest %x' % a)
    return n, bad
if __name__ == '__main__':
    n, bad = quick(open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read(), json.load(open(sys.argv[3]))); print(n, 'Stellen,', len(bad), 'Fehler', bad[:10]); sys.exit(bool(bad))
