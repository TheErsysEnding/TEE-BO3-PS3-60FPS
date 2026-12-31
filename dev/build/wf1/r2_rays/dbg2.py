"""dbg1.py number: repeats case <number> of tmut.py fire client .. 5 and prints what every step does in both programs"""
import sys
src = open('@BO3@/build/wf1/r2_rays/tmut.py', encoding='utf8').read(); WANT = int(sys.argv[1]); only = sys.argv[2:]; sys.argv = ['x', 'fire', 'client', str(WANT + 1), '5']
a, b = src.split("for i in range(N):\n    s, e, mk = ray()")
exec(a)
import json; J = json.load(open(NEWELF[:-4] + '.parts.json'))['parts']; PB = {k: int(v, 16) for k, v in J['attack_fire_pose']['sym'].items() if k in ('.pb_hit', '.pb_geo', '.pb_both', '.o_hit', '.o_geo')}; print(PB)
fx = lambda a, n: [round(x, 4) for x in m.rf(a & 0xffffffff, n)]
def trace(on, s, e, mk):
    log = []; cur = {}
    def h(name, f):
        def g(mm): r = mm.regs.r; log.append((name,) + f(r)); return 'original'
        return g
    q = lambda r, i: r[i] & 0xffffffff
    m.hook(0x191a78, py=h('191a78', lambda r: ()), args=0); m.hook(0x630100, py=h('630100', lambda r: ('%x' % q(r, 3), 'off', m.r32(q(r, 3) + 132))), args=0); [m.hook(PB[x], py=h(x, lambda r: ('%x' % q(r, 3), 'off', m.r32(q(r, 3) + 132), 'r4 %x' % q(r, 4))), args=0) for x in PB]
    m.hook(0x1e2358, py=h('pose', lambda r: ('%x' % q(r, 3), '%x' % q(r, 4))), args=0)
    m.hook(0x631bbc, py=h('calc 631bbc', lambda r: ('%x' % q(r, 3), ' '.join('%08x' % x for x in m.r32(q(r, 4), 6)) if m.mapped(q(r, 4), 24) else '%x' % q(r, 4), ' '.join('%08x' % x for x in m.r32(q(r, 5), 6)) if m.mapped(q(r, 5), 24) else '%x' % q(r, 5))), args=0)
    m.hook(0x630ba8, py=h('630ba8 pieces', lambda r: ('%x' % q(r, 3),)), args=0)
    m.hook(0x630288, py=h('630288 hits', lambda r: ('%x' % q(r, 3), 'best', fx(r[7], 1))), args=0)
    m.hook(0x191f44, py=h('191f44 both results', lambda r: ('%x' % q(r, 27), 'r1', fx(r[1] + 268, 4), 'r2', fx(r[1] + 236, 4), m.r32(q(r, 1) + 236 + 16, 4))), args=0)
    if on:
        m.hook(S['fig:fg_test'], py=h('fg_test', lambda r: ('%x' % q(r, 3), 'mode', r[10])), args=0)
        for nm in ('h_fcl',): pass
    x = one(s, e, mk, on); log.append(('end', x.stop, x.n)); 
    for ad in (*PB.values(), 0x630100, 0x191a78, 0x1e2358, 0x631bbc, 0x630ba8, 0x630288, 0x191f44, S['fig:fg_test']):
        try: m.unhook(ad)
        except Exception: pass
    return log
for i in range(N):
    s, e, mk = ray(); f = rnd.choice(MUT); os_ = rnd.sample(OBJ, min(len(OBJ), rnd.choice((1, 3, 8, len(OBJ))))); st = rnd.getstate()
    def change():
        rnd.setstate(st)
        for o in (os_[:1] if f is maps else os_): f(o)
    if i == WANT:
        print(i, f.__name__, ['%x' % o for o in os_], s, e, '%x' % mk)
        for o in os_: print('  %x' % o, 'off %x' % m.r32(o + 132), 'n', info[o][0], 'bones', info[o][3], 'models', ['%x (%d)' % (x, m.read(x + 188, 1)[0]) for x in info[o][2]], 'calculated', '%x %x %x' % m.r32(o + 96, 3))
        change(); print('  changed off:', ['%x' % m.r32(o + 132) for o in os_])
        L0 = trace(0, s, e, mk); a = out(m.last if hasattr(m, 'last') else type('X', (), dict(stop='ret', r3=0))); m.reset(); change(); L1 = trace(1, s, e, mk); m.reset()
        for nm, L in (('OLD', L0), ('NEW', L1)):
            print('--', nm)
            for l in L:
                if not only or any(o in str(l) for o in only): print('   ', *l)
        break
    change(); x = one(s, e, mk, 0); a = out(x); m.reset(); change(); x = one(s, e, mk, 1); b = out(x); m.reset()
m.close()
