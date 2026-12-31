"""a1.py snap [new]: the effect jobs with the smaller cut of part A1 (43ea24 / 43ea28 = 15 / 60) and without garbage collection on the SPE (A4), old or new programs: time of every job"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/sim'); from sim import *
def go(sn, new, a4=True, quiet=False):
    S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; R = {}
    m.write(0x43ea24, bytes.fromhex('41700000')); m.write(0x43ea28, bytes.fromhex('42700000'))
    for a, f in ((0x2cd6280, 0x84a0), (0x2ceee80, 0x8450), (0x2cbf780, 0x7d58), (0x2d07300, 0x86f0)):
        assert m.read(a + f - 0x4000, 4).hex() == '40f9a04f'
    at = {}
    if new:
        sys.path.insert(0, D + 'ov'); import cmp; J = cmp.json.load(open(cmp.O + 'live.json')); at = cmp.setup(S, J)
    if a4:
        for a, f in ((0x2cd6280, 0x84a0), (0x2ceee80, 0x8450), (0x2cbf780, 0x7d58), (0x2d07300, 0x86f0)): m.write(a + f - 0x4000, bytes.fromhex('35000000'))
    def spu(j, prog, size, a):
        n = S.name(j); r = real(j, *at.get(n, (prog, size)), a); x = struct.unpack('>10Q', m.read(S.spustat, 80))
        if n.startswith('fx_'): R.setdefault(n, []).append((x[0] / 3.2e6, x[2] / 3.2e6, x[3], x[4], x[5])); 
        m.w32(S.spustat, *[0] * 20); return r
    S.spu = spu; r = S.picture(); m.close()
    if not quiet:
        for n, L in R.items(): print('%s %-20s %2d jobs sum %.3f ms wait %.3f, longest %.3f: %s' % (sn, n, len(L), sum(q[0] for q in L), sum(q[1] for q in L), max(q[0] for q in L), ' '.join('%.2f' % q[0] for q in L)))
    return R
if __name__ == '__main__':
    for sn in (sys.argv[1] if len(sys.argv) > 1 else 'fire,r20c').split(','):
        print('OLD'); go(sn, False); print('NEW'); go(sn, True)
