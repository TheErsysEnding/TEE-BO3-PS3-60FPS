import sys, struct; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); r = lambda a: struct.unpack('>I', m.read(a, 4))[0]; fl = lambda a: struct.unpack('>f', m.read(a, 4))[0]
w = r(0xdeda20); print('world %x' % w); print('steps', r(w), 'dt', fl(w + 4), 'callback %x' % r(w + 8), 'step', fl(w + 12))
for o in range(400, 612, 12): print('+%d: %x %x %x' % (o, r(w + o), r(w + o + 4), r(w + o + 8)))
def lst(head, n=400):
    a = r(head + 4); L = []
    while a != head and len(L) < n: L.append(a); a = r(a + 4)
    return L
for h in (404, 416, 428, 440, 452, 464, 476, 488, 500, 512, 524): 
    try: L = lst(w + h); print('list +%d: %d entries' % (h, len(L)), ['%x' % x for x in L[:4]])
    except Exception as e: print(h, 'kein', e)
B = lst(w + 416)
for b in B[:60]:
    p = b + 16; print('%x flags %x 280 %x pos %.1f %.1f %.1f vel %.2f %.2f %.2f  292 %x 236 %x' % (p, r(p + 32), r(p + 280), fl(p), fl(p + 4), fl(p + 8), fl(p + 144), fl(p + 148), fl(p + 152), r(p + 292), r(p + 236)))
print('--- body'); b = r(w + 408) + 16
for i in range(0, 0x1a0, 16): print('+%03x ' % i + ' '.join('%08x' % r(b + i + 4 * k) for k in range(4)), ' '.join('%.3g' % fl(b + i + 4 * k) for k in range(4)))
m.option('mode', 1); T = []
for a in (0x1f24c, 0x209b8, 0x2552c, 0x1ec1c, 0x25480, 0x1dbe0, 0x66ac88, 0x1f1a0, 0x1ad94, 0x6750e8, 0x66be90, 0x1ed80, 0x669e4c, 0x24cdc): m.hook(a, trace=True, args=5)
m.skipjobs()
R = m.call(0x6753ac, 0, check=False) if len(sys.argv) < 2 else None
if R: print('stop', getattr(R, 'stop', None), getattr(R, 'msg', None), 'n', R.n, 'ext', R.ext)
print('calls'); 
for t in m.trace if hasattr(m, 'trace') else []: print(t)
p = m.profile(); p.show(30, 'fn')
