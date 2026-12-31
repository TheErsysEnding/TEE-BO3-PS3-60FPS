"""Does the processor wait for the program code itself (instruction cache)?  icache.py name thread
Every awake sample is sorted by what is special about its instruction: first of a function, behind a call (return), target of a branch, first of a 128 byte line.
The rest of the straight code (same basic blocks) is the yardstick: a first instruction without any wait costs as much as its neighbours."""
import sys, json, collections, re, os; sys.path.insert(0, '@BO3@/src'); NAME, TN = sys.argv[1:3]; sys.argv = ['x']
os.environ.setdefault('BUILD', json.load(open('@BO3@/logs/zm6/%s.prj' % NAME)).get('build', 'bo3zm17l'))
import prof, numpy as np
J = json.load(open(prof.D + NAME + '.prj')); th = J['threads'].index(TN); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(NAME, nt, pw); T = R[:, 4 + pw * th].astype(np.int64); k = J['frame_ms'] / len(T); T = T[T >> 31 == 0]
E = prof.E; W = E.W; B = E.B; C = collections.Counter(int(p) for p in T if B <= p < 0xdb36cc); out = len(T) - sum(C.values())
w = lambda a: W[(a - B) >> 2]
def targets(f, e):
    s = set()
    for a in range(f, e, 4):
        x = w(a); o = x >> 26
        if o == 18 and not x & 1: t = a + ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000
        elif o == 16: t = a + ((x & 0xfffc) ^ 0x8000) - 0x8000
        else: continue
        if f <= t < e: s.add(t)
    return s
F = collections.defaultdict(list)
for p in C: F[prof.fstart(p)].append(p)
K = collections.Counter(); NI = collections.Counter(); lines = set()
for f, P in F.items():
    e = E.fend(f); t = targets(f, e); hot = set(P)
    # blocks that were seen at all
    st = sorted({f} | t | {a + 4 for a in range(f, e, 4) if w(a) >> 26 in (16, 18, 19)} | {e}); 
    for a, b in zip(st, st[1:]):
        n = sum(C.get(p, 0) for p in range(a, b, 4))
        if not n: continue
        for p in range(a, b, 4):
            if p == f: c = 'Funktionsanfang'
            elif p == a and w(p - 4) >> 26 == 18 and w(p - 4) & 1 or p == a and w(p - 4) in (0x4e800421, 0x4e800021): c = 'hinter einem Aufruf'
            elif p % 128 == 0: c = 'neue Zeile, geradeaus'
            elif p == a and p in t: c = 'Sprungziel'
            elif p == a: c = 'hinter einem Sprung'
            else: c = 'mitten im Block'
            K[c] += C.get(p, 0); NI[c] += 1
        for p in range(a & ~127, b, 128): lines.add(p)
tot = sum(K.values()); base = K['mitten im Block'] / NI['mitten im Block']
print('%s %s: wach %.2f ms je Bild, davon im Spielcode %.2f, ausserhalb %.2f' % (NAME, TN, len(T) * k, tot * k, out * k))
for c, n in K.most_common(): print('  %-24s %6.2f ms  %6d Befehle  %.2f mal so lang wie mitten im Block; darueber hinaus %.2f ms' % (c, n * k, NI[c], n / NI[c] / base, max(0, n - NI[c] * base) * k))
print('  beruehrte Zeilen zu 128 Byte: %d = %d KB in %d Funktionen; auf %d Seiten zu 64 KB, %d zu 4 KB' % (len(lines), len(lines) // 8, len(F), len({p >> 16 for p in lines}), len({p >> 12 for p in lines})))
# inside straight blocks that cross a line: first instruction of the line against the four before it
x = y = 0
for f, P in F.items():
    e = E.fend(f); t = targets(f, e)
    for p in range((f + 127) & ~127, e, 128):
        q = [p - 4 * i for i in range(1, 5)]
        if q[-1] < f or any(r in t for r in q[:-1] + [p]) or any(w(r) >> 26 in (16, 18, 19) for r in q): continue
        x += C.get(p, 0); y += sum(C.get(r, 0) for r in q) / 4
print('  geradeaus ueber eine Zeilengrenze: erster Befehl %.2f ms, die vier davor je %.2f ms' % (x * k, y * k))
