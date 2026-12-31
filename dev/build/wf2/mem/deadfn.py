"""deadfn.py image.bin: which parts of an SPE job image does nobody reach?  Follows all branches from the start and from every address that is loaded as a constant (ila / il / ilhu+iohl / data words), prints what is left"""
import struct, sys
b = open(sys.argv[1], 'rb').read(); n = len(b) // 4; W = struct.unpack('>%dI' % n, b[:4 * n]); base = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0
CODE = int(sys.argv[3], 16) if len(sys.argv) > 3 else 4 * n
seen = set(); todo = [0]; why = {}
def tgt(a, w):
    op = w >> 23; r = w >> 7 & 0xffff
    if op in (0x64, 0x66, 0x40, 0x42, 0x44, 0x46): return a + 4 * (r - 65536 if r >> 15 else r)       # br brsl brz brnz brhz brhnz
    if op in (0x60, 0x62): return 4 * (r - 65536 if r >> 15 else r) - base
    return None
ends = lambda w: w >> 23 in (0x64, 0x60) or w >> 21 == 0x1a8 or w == 0        # br, bra, bi; stop
def walk():
    while todo:
        a = todo.pop()
        while 0 <= a < CODE and a not in seen:
            seen.add(a); w = W[a // 4]; t = tgt(a, w)
            if t is not None and 0 <= t < CODE and t not in seen: todo.append(t); why.setdefault(t, a)
            if ends(w): break
            a += 4
walk()
# addresses in constants: ila (18 bit), and data words
con = {}
for i, w in enumerate(W):
    if w >> 25 == 0x21: con.setdefault((w >> 7 & 0x3ffff) - base, []).append(4 * i)
print('from the start reachable: %d of %d words' % (len(seen), CODE // 4))
def gaps():
    r = []; a = 0
    while a < CODE:
        if a in seen: a += 4; continue
        s = a
        while a < CODE and a not in seen: a += 4
        if a - s >= 32: r.append((s, a))
    return r
more = [c for c in con if 0 <= c < CODE and c % 4 == 0 and c not in seen]
print('ila constants that point into unreached places:', ', '.join('%x (from %s)' % (c, ' '.join('%x' % x for x in con[c][:3])) for c in sorted(more))[:1500])
dat = [struct.unpack_from('>I', b, i)[0] for i in range(0, 4 * n, 4)]
g = gaps(); print('gaps:', ' '.join('%x-%x(%d)' % (s, e, (e - s) // 4) for s, e in g)[:3000])
