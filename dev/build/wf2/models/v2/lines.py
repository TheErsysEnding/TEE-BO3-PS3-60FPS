"""lines.py prof [n]: cycles per source line of filt.c (objdump -dl)"""
import sys, re, collections
L = {}; cur = 0
for l in open('@BO3@/build/wf2/models/v2/filt/filt.txt', encoding='utf8', errors='replace'):
    m = re.match(r'.*filt\.c:(\d+)', l)
    if m: cur = int(m[1]); continue
    m = re.match(r'\s*([0-9a-f]+):\t', l)
    if m: L[int(m[1], 16)] = cur
C = collections.Counter(); H = collections.Counter(); tot = 0
for l in open(sys.argv[1]): a, c, h = l.split(); C[L.get(int(a, 16), 0)] += int(c); H[L.get(int(a, 16), 0)] += int(h); tot += int(c)
S = open('@BO3@/build/wf2/models/v2/filt/filt.c', encoding='utf8').read().split('\n'); print('total', tot, '%.3f ms' % (tot / 3.192e6))
for ln, c in sorted(C.items(), key=lambda x: -x[1])[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]: print('%5d %8d cycles %5.1f %% %8d instr | %s' % (ln, c, 100 * c / tot, H[ln], S[ln - 1].strip()[:150] if ln else '?'))
