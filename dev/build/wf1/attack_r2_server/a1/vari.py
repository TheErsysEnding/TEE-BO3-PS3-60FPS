"""vari.py snap [names]: variants of the job order / job sizes on the simulated clock.  end = when main leaves 3e8240 (all lists of the scene are there), measured from the start of fx_update"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); from sched import *
def f2w(x): return struct.unpack('>I', struct.pack('>f', x))[0]
def fxsize(a, b):
    def g(S):
        for q in (0x43e7e4, 0x43e904, 0x43ea24): S.m.w32(q, f2w(a), f2w(b))
    return g
def portsize(a, b): return lambda S: S.m.w32(0x43ea24, f2w(a), f2w(b))
def remsize(a, b): return lambda S: S.m.w32(0x43e904, f2w(a), f2w(b))
def front(*n): return lambda S: S.prio.update({x: 1 for x in n})
def queue(d, q): return lambda S: S.m.w32(d + 0x14, q)
def models(n): return lambda S: S.m.w32(0x3e8644, 0x38800000 | n, 0x38c00000 | n)
def early(S):
    st = {}; m = S.m
    def a(m): st.setdefault('arg', m.regs.r[3] & 0xffffffff); return 'original'
    def b(m): keep = m.regs.copy(); st['no'] = 0; m.call(0x43ea30, st['arg']); st['no'] = 1; m.regs = keep; return 'original'
    def c(m): return 0 if st.get('no') else 'original'
    m.hook(0x43e7f0, py=a); m.hook(0x417d30, py=b); m.hook(0x43ea30, py=c)
V = collections.OrderedDict([
 ('base', []),
 ('fx10/30', [fxsize(10, 30)]), ('fx15/60', [fxsize(15, 60)]), ('port10/30', [portsize(10, 30)]), ('port15/60', [portsize(15, 60)]), ('port6/20', [portsize(6, 20)]),
 ('dyn front', [front('r_dpvs_dynmodel')]), ('port front', [front('fx_update_portalled')]), ('port+dyn front', [front('fx_update_portalled', 'r_dpvs_dynmodel')]),
 ('port+dyn front, port10', [front('fx_update_portalled', 'r_dpvs_dynmodel'), portsize(10, 30)]),
 ('early', [early]), ('early+port10', [early, portsize(10, 30)]), ('early+port10+dyn front', [early, portsize(10, 30), front('r_dpvs_dynmodel')]),
 ('models4', [models(4)]), ('models8', [models(8)]), ('models2', [models(2)]),
 ('early+port10+dyn front+models4', [early, portsize(10, 30), front('r_dpvs_dynmodel'), models(4)]),
 ('early+port10+rem10+dyn front+models4', [early, portsize(10, 30), remsize(10, 30), front('r_dpvs_dynmodel'), models(4)]),
])
def one(snap, fs, helper=2.5, nspe=6, main=1.0):
    S = Sched(snap, T35, helper=helper, nspe=nspe, main=main); S.retry = {}; marks = {}
    old = S.m.hook
    for a, n in ((0x41d668, '41d668'), (0x3e8d08, '3e8d08'), (0x3e93ec, '3e93ec')): S.m.hook(a, py=lambda m, n=n: (marks.setdefault(n, S.t), 'original')[1])
    ev = {}
    for f in fs: f(S)
    if 0x43e7f0 not in S.m.hooks: S.m.hook(0x43e7f0, py=lambda m: 'original')
    h = S.m.hooks[0x43e7f0]; g = h[1]; S.m.hook(0x43e7f0, py=lambda m: (marks.setdefault('fx_update', S.t), g(m))[1])
    S.clock(); r = S.m.call(0x1e4de4, check=False); S.end = S.t; S.marks = marks; S.r = r; S.m.close(); return S
def line(n, S):
    t0 = S.marks['fx_update']; w = {}
    for f, k, x, y, z, o, who in S.sl:
        if who == 'main' and x >= t0 and x < S.marks['3e8d08']: q = w.setdefault(k, [0, 0]); q[0] += y - x; q[1] += z
    print('%-38s end %.3f  whole %.3f | ' % (n, (S.marks['3e8d08'] - t0) / MS, S.end / MS) + ' '.join('%s %.2f(%.2f)' % (k.replace('r_dpvs_', '').replace('fx_update_', '').replace('19741a0', 'SCENE'), a / MS, b / MS) for k, (a, b) in w.items() if a > 0.03 * MS), S.r.stop if S.r.stop != 'ret' else '', flush=True)
if __name__ == '__main__':
    snap = sys.argv[1]; names = sys.argv[2].split(';') if len(sys.argv) > 2 else V; O = dict(x.split('=') for x in sys.argv[3:])
    for n in names:
        try: line(n, one(snap, V[n], helper=float(O.get('helper', 2.5)), nspe=int(O.get('spe', 6)), main=float(O.get('main', 1))))
        except Exception as e: print(n, 'ERROR', str(e)[:300], flush=True)
