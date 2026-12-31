"""which code writes 1aa1880..1aa1a40 in the snapshot r20c"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); sys.argv = ['x', '']; from front import *
S = F('r20c', T36, order='lazy', skip=['entity_offload_spu']); m = S.m; F.mode = int(0); F.info = []; F.ans = []; C = collections.Counter(); sp = collections.Counter()
real = Sim.run
def run(s, j):
    b = m.read(0x1aa1880, 0x1c0); r = real(s, j); a = m.read(0x1aa1880, 0x1c0)
    if a != b:
        C[s.name(j)] += 1
        for i in range(0, len(a), 4):
            if a[i:i + 4] != b[i:i + 4]: sp['%x' % (0x1aa1880 + i)] += 1
    return r
Sim.run = run
def end(m): raise SystemExit
m.hook(0x3e8d08, py=end)
try: S.clock(); S.m.call(0x1e4de4, check=False)
except SystemExit: pass
print('jobs that change the area', C, 'words', dict(sorted(sp.items()))); S.m.close()
