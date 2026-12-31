import sys; from pic import *
for s in sys.argv[1:] or ['r20c', 'fire']:
    m = pic(s); L = []
    def note(mm): L.append(('%x' % (mm.regs.pc & 0xffffffff), '%x' % (mm.regs.lr & 0xffffffff), ['%x' % (x & 0xffffffff) for x in mm.regs.r[3:6]], '%.4f' % mm.regs.fl(1))); return 'original'
    for f in (0x6753ac, 0x675280, 0x674ea8, 0x1bfa8, 0x1b7d0, 0x1e70c, 0x1f24c, 0x25480, 0x2552c, 0x209b8, 0x20854, 0x1ad94, 0x6844d8, 0x676a24, 0x67cc48, 0x6f0ee0, 0x7c7c44): m.hook(f, py=note)
    r = go(m); print(s, r.n, m.where(r)[:100]); print('count of L', len(L)); [print('  ', *x) for x in L[:40]]
    if os.path.exists(H + 'nuge.log'): print(open(H + 'nuge.log').read())
    m.close()
