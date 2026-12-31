"""Compares files decrypted by RPCS3 with the ELF they were signed from."""
import struct, os, sys
os.chdir('@BO3@/build/sign')
ALL = (('zmauto', 'elf'), ('auto', 'prx'), ('zmtest', 'elf'), ('test', 'prx'), ('zmdetail', 'elf'), ('zmmess', 'elf'), ('zmdebug', 'elf'), ('mpmess', 'elf'), ('mpdebug', 'elf'), ('prof', 'prx'))
if len(sys.argv) > 1: ALL = [(n, 'prx' if n in ('auto', 'prof', 'test') else 'elf') for n in sys.argv[1:]]
for n, e in ALL:
    a = open(n + '.' + e, 'rb').read(); q = [p for p in ('dec/%s.elf' % n, 'dec/%s.prx' % n) if os.path.exists(p)]
    if not q: print(n, 'nicht entschluesselt'); continue
    b = open(q[0], 'rb').read(); k = struct.unpack_from('>H', a, 56)[0]; ph = struct.unpack_from('>Q', a, 32)[0]
    R = [struct.unpack_from('>IIQQQQQQ', a, ph + 56*i) for i in range(k)]
    print(n, 'Kopf gleich', a[:64] == b[:64], a[ph:ph+56*k] == b[ph:ph+56*k], 'Segmente gleich', [a[p[2]:p[2]+p[5]] == b[p[2]:p[2]+p[5]] for p in R])
