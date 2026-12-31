"""allseg.py : all call sites of the scene 16dee0 plus the inner marks of the figures (fig1 up to the switch, fig2 = rest) for both snapshots -> seg_all_<snap>.pkl"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from seg import *
def sites(m, fn, lo, hi):
    out = []; code = m.read(lo, hi - lo + 4)
    for a in range(lo, hi + 4, 4):
        w = struct.unpack('>I', code[a - lo:a - lo + 4])[0]
        if w >> 26 == 18: t = (w & 0x3fffffc) - ((w & 0x2000000) << 1) + a; (w & 1 or not fn <= t < hi + 0x100) and out.append((a, t))
    return out
if __name__ == '__main__':
    from tst import mach
    m = mach('fire', 'main'); s = sites(m, 0x16dee0, 0x16df98, 0x16f42c); m.close()
    M = [('%x' % a, a) for a, t in s if a not in (0x16eaf4,)] + [('pred', 0xdc3dec), ('um', 0xdc3df0), ('fig2', 0xdc3de0), ('nach', 0x16eaf8), ('ende', 0x16f430), ('vor', 0x16e7d4)]
    for snap in ('r20c', 'fire'): run(snap, 'all', M)
