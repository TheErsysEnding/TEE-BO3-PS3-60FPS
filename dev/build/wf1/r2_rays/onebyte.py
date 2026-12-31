"""onebyte.py snap part addr: value of a place after the main picture with the old and the new program, and who writes it"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
snap, part, ad = A[0], A[1], int(A[2], 16); m = rig(snap, 'main'); m.option('cleanstack', 1); W, S, K = load_parts(m, part.split(','), on=False)
for on in (0, 1):
    for a, o, w in W: m.w32(a, w if on else o)
    x = run(m, 'main'); q = ad & ~15; print('new' if on else 'old', m.read(q, 32).hex(' ', 4)); m.reset(); print('  before', m.read(q, 32).hex(' ', 4))
m.close()
