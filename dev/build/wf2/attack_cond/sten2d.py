"""sten2d.py: who touches the stencil memory in the recordings: every clear with its target, every draw with the stencil test on, per step and depth target"""
import walk, collections
for rec in ('frame2', 'frame3'):
    T = walk.load(rec); D = T['draws']; print('==', rec, 'steps', max(d['step'] for d in D))
    ev = [(c[0], 'clear', c) for c in T['clears']] + [(d['n'], 'draw', d) for d in D]
    for c in T['clears']:
        n, v, s, a, ctgt, ztgt, x, y, fmt, pit, zp, mrt, sx, sy, zc, cc, mask, cond = c
        print('clear before draw %4d step %2d bits %02x target c %s z %s size %s %s fmt %s scissor %s %s zval %s col %s cond %s' % (n, s, v, *['%x' % q if q is not None else '-' for q in (ctgt, ztgt, x, y, fmt, sx, sy, zc, cc, cond)]))
    G = collections.OrderedDict()
    for d in D:
        s = d['st']
        if s.get(0x328): G.setdefault((d['step'], s.get(0x214), s.get(0x210), s.get(0x32c), s.get(0x330), s.get(0x334), s.get(0x338), s.get(0x33c), s.get(0x340), s.get(0x344), s.get(0x324)), []).append(d['d'])
    for k, v in G.items(): print('stencil on: step %d z %x c %x mask %x func %x ref %x fmask %x ops %x %x %x colourmask %x' % tuple(q if q is not None else 0 for q in k), 'draws', len(v), v[:6])
    # which 2D step targets
    Q = collections.OrderedDict()
    for d in D:
        s = d['st']; Q.setdefault((d['step'], s.get(0x210), s.get(0x214), s.get(0x20c), s.get(0x22c), s.get(0x208), s.get(0x200), s.get(0x204)), []).append(d['n'])
    for k, v in Q.items():
        if k[0] < 6 or k[0] > 38: print('  step %2d c %x z %x pitch %x %x fmt %x size %x %x' % tuple(q or 0 for q in k), 'draws', len(v), 'first', v[0])
