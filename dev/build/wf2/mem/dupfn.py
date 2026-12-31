"""dupfn.py file imagehex size: functions of an SPE job that are there twice (same instructions; branches inside compared by distance, calls and constants by target): the second one is free room after its callers have been sent to the first one"""
import struct, sys, collections
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); at, size = int(sys.argv[1], 16), int(sys.argv[2]); b = E[at - 0x10000:at - 0x10000 + size]; n = len(b) // 4; W = struct.unpack('>%dI' % n, b[:4 * n])
def tgt(a, w):
    op = w >> 23; r = w >> 7 & 0xffff
    if op in (0x64, 0x66, 0x40, 0x42, 0x44, 0x46): return a + 4 * (r - 65536 if r >> 15 else r)
def lrel(a, w):
    if w >> 23 in (0x67, 0x47): r = w >> 7 & 0xffff; return a + 4 * (r - 65536 if r >> 15 else r)        # lqr / stqr
    if w >> 25 == 0x9: r = (w >> 7 & 0xffff); return a + 4 * (r - 65536 if r >> 15 else r)                 # hbrr: rough
calls = collections.Counter(tgt(4 * i, w) for i, w in enumerate(W) if w >> 23 == 0x66)
ends = sorted(calls); F = {}
for k, f in enumerate(ends):
    if f < 0 or f >= 4 * n: continue
    # until bi $0 with nothing that jumps behind it
    a = f; far = f; code = []
    while a < 4 * n:
        w = W[a // 4]; t = tgt(a, w); op = w >> 23
        if t is not None and op != 0x66 and f <= t < f + 0x2000: far = max(far, t)
        if w >> 25 == 0x9 >> 0 and False: pass
        if t is not None: x = ('b', op, w & 127, t - f if op != 0x66 and f <= t <= f + 0x1000 else ('abs', t))
        elif lrel(a, w) is not None and w >> 23 in (0x67, 0x47): x = ('m', w >> 23, w & 127, lrel(a, w))
        elif w >> 24 in (0x12, 0x10) : x = ('h',)
        else: x = w
        code.append(x); a += 4
        if (w >> 21 == 0x1a8 or (op == 0x64 and not f <= t < a + 0x400)) and a > far: break
    F[f] = tuple(code)
G = collections.defaultdict(list)
for f, c in F.items(): G[c].append(f)
tot = 0
for c, L in sorted(G.items(), key=lambda q: -len(q[0])):
    if len(L) > 1 and len(c) > 4: print('%4d words: ' % len(c) + ' '.join('%x(%d calls)' % (f, calls[f]) for f in L)); tot += len(c) * (len(L) - 1)
print('free by joining:', tot, 'words;', len(F), 'functions')
