"""spefn.py file.txt: functions of a disassembled SPE program (targets of brsl), size, callers, special instructions (channel, DMA)"""
import re, sys, collections
L = []
for l in open(sys.argv[1], encoding='latin1'):
    m = re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(\S+)\s*(.*)', l)
    if m: L.append((int(m[1], 16), int(m[2].replace(' ', ''), 16), m[3], m[4].strip()))
A = {a: i for i, (a, w, o, x) in enumerate(L)}; F = collections.defaultdict(list)
for a, w, o, x in L:
    if o in ('brsl', 'brasl'):
        t = int(re.search(r'0x([0-9a-f]+)', x)[1], 16); F[t].append(a)
S = sorted(F); print(len(L), 'words', len(S), 'functions')
for i, f in enumerate(S):
    e = S[i + 1] if i + 1 < len(S) else L[-1][0] + 4
    ch = collections.Counter(o for a, w, o, x in L if f <= a < e and o in ('wrch', 'rdch', 'rchcnt', 'csflt', 'cflts', 'fm', 'fma', 'frest', 'frsqest', 'bisl', 'stop'))
    print('%6x %5d words, called %2d from %s | %s' % (f, (e - f) // 4, len(F[f]), ' '.join('%x' % x for x in F[f][:6]), ' '.join('%s %d' % k for k in ch.items())))
