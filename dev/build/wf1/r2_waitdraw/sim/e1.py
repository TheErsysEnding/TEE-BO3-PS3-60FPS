"""how much would it bring to draw the scene models and figures while the effects are still computed (part E)?  hooks, timing only"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from vari import *
W = (0xe0ceb0, 0xe0d030, 0xe0d000, 0xe0d060); G1, G2 = 0x1c24cd0, 0x1c24d00
def E(where=0x41e8a0):
    def g(S):
        m = S.m; st = {}
        def a(m):
            keep = m.regs.copy(); r20 = m.regs.r[20] & 0xffffffff; t = S.t
            for w in W: m.call(0x61e640, w)
            st['n0'] = m.r32(0x1bf461c); m.call(0x3e93ec, r20); m.call(0x3e8050, G1, 0x30, G2, 0x30); m.call(0x3e8480, r20, G1, G2); st['on'] = 1
            m.regs = keep; S.marks2 = (t, S.t); return 'original'
        def b(m):
            if not st.get('on'): return 'original'
            st['n1'] = m.r32(0x1bf461c); S.nmod = st['n0'], st['n1']; return 'original' if st['n1'] != st['n0'] else 0
        def c(m): return 0 if st.get('on') else 'original'
        def d(m):
            if not st.get('on') or st.get('in'): return 'original'
            if st['n1'] == st['n0']: return 0
            keep = m.regs.copy(); st['in'] = 1; C = (0x1bcfa14, 0x1c23228, 0x1c0d220, 0x1c18e24, 0x1c2322c); old = [m.r32(x) for x in C]
            for x in C: m.w32(x, 0)
            m.w32(0x1bf461c, st['n1'] - st['n0']); m.call(0x3e8480, m.regs.r[20] & 0xffffffff, G1, G2)
            for x, v in zip(C, old): m.w32(x, v)
            m.w32(0x1bf461c, st['n1']); st['in'] = 0; m.regs = keep; return 0
        def f(m):
            if st.get('in'): r1 = m.regs.r[1] & 0xffffffff; m.w32(r1 + 0x9c, st['n0'])
            return 'original'
        def off(m): st.clear(); return 'original'
        m.hook(where, py=a); m.hook(0x3e93ec, py=lambda m: b(m) if m.regs.lr & 0xffffffff == 0x41e9b8 else 'original'); m.hook(0x3e8050, py=lambda m: c(m) if m.regs.lr & 0xffffffff == 0x41e9e0 else 'original')
        m.hook(0x3e8480, py=lambda m: d(m) if m.regs.lr & 0xffffffff == 0x41e9f4 else 'original'); m.hook(0x3e8640, py=f); m.hook(0x41d668, py=lambda m: (S.marks_.setdefault('41d668', S.t), off(m))[1])
    return g
def mk(S): S.marks_ = {}
V2 = collections.OrderedDict([('base', []), ('E', [mk, E()]), ('E+m4', [mk, E(), models(4)]), ('port15/60', [portsize(15, 60)]), ('port15/60+E', [portsize(15, 60), mk, E()]), ('port15/60+E+m4', [portsize(15, 60), mk, E(), models(4)]), ('port15/60+E+m4+front', [portsize(15, 60), mk, E(), models(4), front('fx_update_portalled')])])
if __name__ == '__main__':
    for sn in sys.argv[1].split(','):
        for n in (sys.argv[2].split(';') if len(sys.argv) > 2 else V2):
            S = one(sn, V2[n]); line(sn + ' ' + n, S); t0 = S.marks['fx_update']
            print('     models', getattr(S, 'nmod', None), 'E block', [round((x - t0) / MS, 3) for x in getattr(S, 'marks2', ())], 'asleep in all waits of main %.3f' % (sum(z for f, k, x, y, z, o, who in S.sl if who == 'main' and x >= t0 and x < S.marks['3e8d08']) / MS), ' '.join('%x:%s %.2f-%.2f(%.2f)' % (f, k.replace('r_dpvs_', '').replace('19741a0', 'SCENE'), (x - t0) / MS, (y - t0) / MS, z / MS) for f, k, x, y, z, o, who in S.sl if who == 'main' and x >= t0 and x < S.marks['3e8d08'] and y - x > 0.05 * MS))
