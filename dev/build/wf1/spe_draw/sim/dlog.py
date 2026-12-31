"""dlog.py snap: transfer lists of all drawing and patch jobs of one picture -> out/dl_<snap>.pkl: [(program, nr, records, result)], record = kind, size, address, instruction, caller"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
def logs(S, names=DR):
    m = S.m; real = S.spu; L = []
    def spu(j, prog, size, a):
        n = S.name(j)
        if n not in names: return real(j, prog, size, a)
        m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); x = struct.unpack('>10Q', m.read(S.spustat, 80)); b = open(D + 'sim/out/spulog.bin', 'rb').read()
        L.append((n, j.nr, [(k & 255, sz, ea, pc & 0xffffff, (k >> 8 & 0xffff) * 4 | pc >> 24 << 24) for k, sz, ea, pc in struct.iter_unpack('<4I', b)], x)); return r
    S.spu = spu; return L
if __name__ == '__main__':
    sn = sys.argv[1]; S = DSim(sn); t = D + 'sim/out/fp_%s.pkl' % sn
    if os.path.exists(t): S.m.write(0x2c96100, pickle.load(open(t, 'rb'))[0])
    L = logs(S); S.picture(); S.rest(); pickle.dump(L, open(D + 'sim/out/dl_%s.pkl' % sn, 'wb')); print(sn, len(L), sum(len(x[2]) for x in L), 'records')
