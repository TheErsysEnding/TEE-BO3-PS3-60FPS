"""deadfn2.py image.bin [codeend hex]: unreached code of an SPE job image: start = 0, all ila constants (minus 0x4000) that point into the code, all data words behind the code that look like code addresses"""
import struct, sys
b = open(sys.argv[1], 'rb').read(); n = len(b) // 4; W = struct.unpack('>%dI' % n, b[:4 * n]); CODE = int(sys.argv[2], 16) if len(sys.argv) > 2 else 4 * n
def tgt(a, w):
    op = w >> 23; r = w >> 7 & 0xffff
    if op in (0x64, 0x66, 0x40, 0x42, 0x44, 0x46): return a + 4 * (r - 65536 if r >> 15 else r)
ends = lambda w: w >> 23 in (0x64, 0x60) or w >> 21 == 0x1a8
seen = set()
def walk(todo):
    while todo:
        a = todo.pop()
        while 0 <= a < CODE and a not in seen:
            seen.add(a); w = W[a // 4]; t = tgt(a, w)
            if t is not None and 0 <= t < CODE and t not in seen: todo.append(t)
            if ends(w): break
            a += 4
walk([0]); print('reached from the start: %d words' % len(seen))
for rnd in range(10):
    new = []
    for i, w in enumerate(W):
        a = 4 * i
        if a < CODE:
            if a in seen and w >> 25 == 0x21: t = (w >> 7 & 0x3ffff) - 0x4000
            elif a in seen and w >> 23 == 0x81: t = (w >> 7 & 0xffff) - 0x4000        # il
            else: continue
        else: t = w - 0x4000
        if 0 <= t < CODE and t % 4 == 0 and t not in seen: new.append((t, a))
    if not new: break
    print('round', rnd, 'taken by address:', ' '.join('%x(at %x)' % x for x in new[:40])); walk([t for t, a in new])
g = []; a = 0
while a < CODE:
    if a in seen: a += 4; continue
    s = a
    while a < CODE and a not in seen: a += 4
    if any(W[x // 4] not in (0x00200000, 0x40200000, 0x40200000, 0) for x in range(s, a, 4)) and a - s >= 24: g.append((s, a))
print('unreached:', ' '.join('%x-%x(%d)' % (s, e, (e - s) // 4) for s, e in g), 'sum', sum(e - s for s, e in g) // 4, 'words')
