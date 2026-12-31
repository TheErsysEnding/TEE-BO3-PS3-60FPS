"""Which way (branch bit 1) and which program do the figure draws of the recordings take? And: which of the new programs are drawn at all (steps, corners)"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/vp')
from vplib import *
import json
FIG = set()
d = open('@BO3@/build/wf2/attack_vp/v19.bin', 'rb').read(); n, = struct.unpack_from('<I', d); k = 4
W = {}
for _ in range(n):
    a, nw = struct.unpack_from('<2I', d, k); W[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
    if nw > 12 and W[a][5] >> 27 == 17: FIG.add(a)
print(len(FIG), 'figure programs')
OUT = {}
for name in sys.argv[1:]:
    m = Mem().cmd(name if '/' not in name else name); C = collections.Counter(); N = collections.Counter(); P = collections.defaultdict(collections.Counter); U = collections.Counter(); S = set()
    for q in frame(m):
        U[q.vp] += q.n
        if q.vp in FIG: C[q.step, q.bits] += 1; N[q.step, q.bits] += q.n; P[q.vp][q.bits] += q.n
    print(name.split('/')[-2] if '/' in name else name, 'draws of figures by (step, branch bits):', sorted((k, C[k], N[k]) for k in C)); print('   programs of the map drawn at all: %d, corners %d; not in the list: %s' % (len(U), sum(U.values()), [hex(a or 0) for a in U if a not in W][:8]))
    OUT[name] = {'%x' % a: n for a, n in U.items() if a}
json.dump(OUT, open('@BO3@/build/wf2/attack_vp/drawn.json', 'w'))
