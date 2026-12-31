"""texseg.py : which steps of the scene behind the texture round (43878c, called at 418ffc) read or write what it writes or reads; both snapshots"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from allseg import *
from tst import mach
m = mach('fire', 'main'); s = sites(m, 0x16dee0, 0x16df98, 0x16f42c); m.close()
M = [('%x' % a, a) for a, t in s if a not in (0x16eaf4,)] + [('pred', 0xdc3dec), ('um', 0xdc3df0), ('fig2', 0xdc3de0), ('nach', 0x16eaf8), ('ende', 0x16f430), ('vor', 0x16e7d4), ('TEX', 0x418ffc), ('texend', 0x419004)]
JUNK = [(0xe464a0, 0xe464a8), (0xe464d8, 0xe464e0), (0xe46800, 0xe46804), (0xe46840, 0xe46848), (0xe46524, 0xe4652c), (0x10000000, 0x10010000), (0xd0050680, 0xd0050680 + 112)]
for snap in ('r20c', 'fire'):
    S = run(snap, 'tex', M); i = [k for k, x in enumerate(S) if x[0] == 'TEX'][0]
    f = lambda w, sp: {x for x in w if not 0xd0000000 <= x < 0xd1000000 and not any(a <= x < b for a, b in JUNK)}; g = lambda r, sp: {x for x in r if not 0xd000000 <= x < 0xd100000}
    RT, WT = g(rset(S[i][1]), 0), f(wset(S[i][2]), 0); WT16 = {x >> 4 for x in WT}; print(snap, 'round reads %d pieces, changes %d bytes' % (len(RT), len(WT)), show(WT, 60))
    for n, R, W, sp in S[i + 1:]:
        r, w = g(rset(R), sp), f(wset(W), sp); a = {x for x in WT if x >> 4 in r}; b = {x for x in w if x >> 4 in RT}; c = w & WT
        if a or b or c: print('  %-8s %s%s%s' % (n, 'reads what the round writes: %s ' % show(a, 12) if a else '', 'writes what the round reads: %s ' % show(b, 12) if b else '', 'both write: %s' % show(c, 12) if c else ''))
