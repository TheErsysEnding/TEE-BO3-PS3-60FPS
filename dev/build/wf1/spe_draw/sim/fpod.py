"""fpod.py snap: every program that reaches the shortener in the patch jobs of one picture (steady state: table filled by a first run), saved to out/fp_<snap>.pkl; prints duplicates"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
TB = 0x2c96100
def run(sn, tab=None, dump=None):
    S = DSim(sn); m = S.m; S.picture()
    if tab: m.write(TB, tab)
    if dump: m.call(SPUOPT, 9, dump)
    S.rest(); m.call(SPUOPT, 9, 0xffffffff); t = m.read(TB, 512); r = [j for j in S.done if S.name(j) == 'r_shaderpatch_ps3']; return t, r
def load(p):
    b = open(p, 'rb').read(); o = 0; R = []
    while o < len(b): j, n = struct.unpack_from('<2I', b, o); R.append((j, b[o + 8:o + 264], b[o + 264:o + 264 + n])); o += 264 + n
    return R
if __name__ == '__main__':
    sn = sys.argv[1]; t, r = run(sn); print('first run: %d jobs %.3f ms' % (len(r), sum(j.res[0] for j in r) / 3.2e6) if r else 'no res'); t2, r = run(sn, t, 0x9900); print('table filled: %.3f ms' % (sum(j.res[0] for j in r) / 3.2e6) if r else ''); R = load(D + 'sim/out/dump.bin'); pickle.dump((t, R), open(D + 'sim/out/fp_%s.pkl' % sn, 'wb'))
    print(len(R), 'programs; table', collections.Counter(t))
