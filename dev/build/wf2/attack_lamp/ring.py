"""ring.py: pixel programs per step of the recorded pictures: how many calls use a program out of the rings of the job r_shaderpatch (copies with numbers of this picture)"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/sim/lamp'); from full import *
sys.path[:0] = ['@BO3@/build/wf2/shadow', '@BO3@/src']
from sm import M, walk, frame_start, NAMES
for rec in ('frame1', 'frame2', 'frame3'):
    m = M(rec); best = max(frame_start(m), key=lambda s: sum(1 for x in walk(m, s))); step = -1; base = m.h[14]; ng = len(NAMES); C = {}
    for a, me, v in walk(m, best):
        if isinstance(me, str): break
        if me & 0xffff == 0x1800:
            k = (v[0] >> 4 & 0xfffff) - base
            if 0 <= k < 8 * ng: step = (k % (2 * ng)) >> 1 if not k & 1 else -1
        if me & 0xffff == 0x8e4:
            o = v[0] & ~3; r = v[0] & 3 == 1 and (0xdfa0000 <= o < 0xdfa0000 + 0x148000 or 0xe3a0000 <= o < 0xe3a0000 + 0x148000); c = C.setdefault(step, [0, 0, set()]); c[r] += 1
            if not r: c[2].add(v[0])
    print(rec, ' '.join('%d:%d/%d' % (s, C[s][1], C[s][0]) for s in sorted(C)), '   (step: programs from the rings / fixed ones)'); print('    fixed programs in steps 7 to 12:', {s: ['%x' % x for x in sorted(C[s][2])][:12] for s in C if 7 <= s <= 12})
