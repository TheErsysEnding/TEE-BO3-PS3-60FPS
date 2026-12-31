"""reloc.py elfA elfB part ...: is the part the same code in both finished builds? Words that differ must be branches with the same meaning (inside the part: same offset, into another part: same part and offset, into the game: same address) or halves of an address that points to the same byte of the same work memory"""
import sys, json, struct; sys.path.insert(0, '@BO3@/build/wf1/attack_fig'); from same_elf import Elf
D = '@BO3@/build/patch/'; A = sys.argv[1:]; E = [Elf(D + x + '.elf') for x in A[:2]]; P = [{k: (int(v['at'], 16), v['size'], v) for k, v in json.load(open(D + x + '.parts.json'))['parts'].items()} for x in A[:2]]
def where(i, a):
    for k, (at, n, v) in P[i].items():
        if at <= a < at + max(n, 4): return k, a - at
    return 'game', a
def work(i):                                                             # work memory of the parts: name -> address
    w = {}
    for k, (at, n, v) in P[i].items():
        for d, x in (v.get('defs') or {}).items():
            try: w[k + '.' + d] = int(str(x), 0)
            except ValueError: pass
    return w
def br(w, a):
    op = w >> 26
    if op == 18: d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; return a + d if not w & 2 else d
    if op == 16: d = w & 0xfffc; d -= (d & 0x8000) << 1; return a + d
for k in A[2:] or P[0]:
    if k not in P[0] or k not in P[1]: print(k, 'not in both'); continue
    (a0, n0, v0), (a1, n1, v1) = P[0][k], P[1][k]; b = [struct.unpack('>%dI' % (n // 4), e.read(a, n & ~3)) for e, a, n in ((E[0], a0, n0), (E[1], a1, n1))]; bad = []; nb = na = 0; vals = {}
    if n0 != n1: print(k, 'SIZE', n0, n1); continue
    for i, (x, y) in enumerate(zip(*b)):
        if x == y: continue
        tx, ty = br(x, a0 + 4 * i), br(y, a1 + 4 * i)
        if tx is not None and ty is not None and x >> 26 == y >> 26 and x & 3 == y & 3:
            nb += 1; (p, o), (q, r) = where(0, tx), where(1, ty)
            if (p, o) != (q, r): bad.append(('branch', '%x' % (4 * i), p, '%x' % o, q, '%x' % r))
        elif x >> 16 == y >> 16 or (x >> 26 in (14, 15, 24, 32, 36, 40, 34, 38, 44, 48, 50, 52, 54, 58, 62) and x >> 16 == y >> 16): na += 1; vals[4 * i] = (x & 0xffff, y & 0xffff)
        else: bad.append(('word', '%x' % (4 * i), '%08x' % x, '%08x' % y))
    # addresses: lis rX,h ; op rY,l(rX) or ori/addi with rX, searched forward from every lis
    ad = set()
    for i in range(len(b[0])):
        if b[0][i] >> 26 == 15 and not b[0][i] >> 16 & 31 or b[0][i] >> 26 == 15:
            r = b[0][i] >> 21 & 31
            for j in range(i + 1, min(i + 80, len(b[0]))):
                x, y = b[0][j], b[1][j]; op = x >> 26
                if op in (14, 32, 36, 40, 34, 38, 44, 48, 50, 52, 54, 58, 62) and x >> 16 & 31 == r or op == 24 and x >> 21 & 31 == r:
                    s = lambda w, l: ((w & 0xffff) << 16) + ((l & 0xffff) - ((l & 0x8000) << 1) if op != 24 else l & 0xffff) & 0xffffffff
                    u, v = s(b[0][i], x), s(b[1][i], y)
                    if u != v: ad.add((u, v))
                if (op in (14, 15, 32, 34, 40, 58, 24) and (x >> 21 & 31 if op != 24 else x >> 16 & 31) == r) or x == 0x4e800020: break
    print('%-14s %x -> %x, %d words, branches moved %d, address halves %d, WRONG %s | addresses %s' % (k, a0, a1, len(b[0]), nb, na, bad[:6], sorted(('%x -> %x (%+x)' % (u, v, v - u)) for u, v in ad)[:14]))
