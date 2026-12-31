"""pereff.py snap [old]: time of every single effect inside the portalled jobs (cut of A1, no collection): from the exchange that claims it to the release"""
import sys; from a1 import *
def go2(sn, new=True, cut=True):
    S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; at = {}; R = []; m.call(SPUOPT, 4)
    if cut: m.write(0x43ea24, bytes.fromhex('41700000')); m.write(0x43ea28, bytes.fromhex('42700000'))
    if new:
        sys.path.insert(0, D + 'ov'); import cmp; J = cmp.json.load(open(cmp.O + 'live.json')); at = cmp.setup(S, J)
    for a, f in ((0x2cd6280, 0x84a0), (0x2ceee80, 0x8450), (0x2cbf780, 0x7d58), (0x2d07300, 0x86f0)): m.write(a + f - 0x4000, bytes.fromhex('35000000'))
    def spu(j, prog, size, a):
        n = S.name(j)
        if n != 'fx_update_portalled': return real(j, prog, size, a)
        m.call(SPUOPT, 6); m.call(SPUOPT, 1); r = real(j, *at.get(n, (prog, size)), a); m.call(SPUOPT, 2); m.call(SPUOPT, 7); L = open(D + 'sim/out/spulog.bin', 'rb').read(); x = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20)
        c = []; cur = None; last = 0; first = None
        for i in range(0, len(L), 64):
            q = struct.unpack_from('<16I', L, i); st = [v - 4 for v in q[6:14] if v]
            if first is None: first = q[4]
            if 0x116c0 in st and q[0] == 2: cur = (q[2] & ~127, q[4], None)      # getllar of the claim
            if 0x116d4 in st and q[0] == 2 and cur: c.append([cur[0], cur[1], cur[1]])
            if c: c[-1][2] = q[4] if any(0x116d4 <= v <= 0x11be4 for v in st) else c[-1][2]
        lo, hi = struct.unpack('>2I', j.b[0x38:0x40]); R.append((j.nr, lo, hi, x[0] / 3.2e6, [(e, (b - a_) / 3.2e6) for e, a_, b in c])); return r
    S.spu = spu; S.picture(); m.close(); return R
if __name__ == '__main__':
    for sn in (sys.argv[1] if len(sys.argv) > 1 else 'fire,r20c').split(','):
        for nr, lo, hi, t, c in go2(sn):
            print(sn, nr, '%x..%x' % (lo, hi), '%.3f ms' % t, len(c), 'effects:', ' '.join('%.3f' % d for e, d in c))
