"""org.py: origin of the bone jobs in the snapshots and where the same three numbers lie elsewhere"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/order'); import snap, numpy as np, struct
for n in ('r20', 'fire', 'r20c'):
    try: m = snap.S(n)
    except Exception as e: print(n, e); continue
    o = [m.f(0x2552200 + 0x11c + 4 * i) for i in range(3)]; fd = m.u(0xe0be58); print(n, 'origin', o, 'fd %x' % fd)
    for f in (fd, {0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}.get(fd, fd)): print('  camera of fd %x: eye' % f, [m.f(f + 0x85100 + 4 * i) for i in range(4)], 'picture', m.u(f + 0xca60c))
    key = struct.pack('>2f', o[0], o[1]); L = []
    for b, l, q in m.R:
        k = m.d.find(key, q, q + l)
        while k >= 0 and len(L) < 60: L.append(b + k - q); k = m.d.find(key, k + 4, q + l)
    print('  same x, y at', ['%x' % a for a in L])
    print('  table', [(hex(i * 4), '%08x' % m.u(0x2552200 + 4 * i), round(m.f(0x2552200 + 4 * i), 3)) for i in range(60, 90)])
