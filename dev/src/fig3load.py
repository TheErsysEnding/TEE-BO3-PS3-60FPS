"""Puts the third version of the figure programs into the running match (patched EBOOT, second version in memory) and back: fig3load.py on|off|dry"""
import sys, struct, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import vpopt3; from vpopt3 import *; OPT.update(sys.argv[2:]); import ldfile; from ps3 import ftp, get; from remote import send; import vpheap
P = vpheap.load(); T = {a: q for a, q in P.items() if any(w[1] >> 22 & 31 == 25 for w in q[0])}; two, three = {}, {}
for a, q in T.items():
    n = len(q[3]) // 4; W, N, O = level2(q[0], q[1]); W[46] = q[0][13]; two[a] = struct.pack('>%dI' % n, *block2([tuple(x) for x in W], N, q[3])); W, N, F = level3(q[0], q[1]); three[a] = struct.pack('>%dI' % n, *block2([tuple(x) for x in W], N, q[3]))
f = ftp(); L = sorted(T); now = {}
for k in range(0, len(L), 60):
    a = send(f, 'gpu 1; wait 200; snap ' + ' '.join('%x %x' % (x, len(two[x])) for x in L[k:k + 60]), 40, 1.5); assert 'snap ok' in a, a; d = get(f, '/dev_hdd0/tmp/tee_dump.bin'); i = 64
    while i + 8 <= len(d): x, n = struct.unpack('>II', d[i:i + 8]); now[x] = d[i + 8:i + 8 + n]; i += 8 + n
st = {a: '2' if now[a] == two[a] else '3' if now[a] == three[a] else '?' for a in L}; print('im Speicher:', {k: list(st.values()).count(k) for k in set(st.values())})
if sys.argv[1] != 'dry':
    new = three if sys.argv[1] == 'on' else two; print(ldfile.load(f, [(a, new[a]) for a in L])[-200:])
f.quit()
