"""swtest.py: the switch values and a full command memory in the complete game jobs (r20): 0 = nothing may change; 1/4/8 act only in their lists; counters add up; small LIMIT: the rest of the draws stays as the game wrote them, nothing breaks"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2']; from jobrun import *
m = Mem('r20'); fd = m.u(0xe0be58); used = m.u(fd + 0xda268)
def go(n, kind, label, sw, head={}, ctr=None):
    Xo, b, mo, uo, lo, hd = job(m, n, kind, 'o', fd=fd)
    ex = (lambda s, m, pool: None); Xn, b, mn, un, ln, hd = job(m, n, kind, 'n', sw=sw, fd=fd, head=head); old = follow(m, b, mo, hd, used); new = follow(m, b, mn, hd, used); T = compare(m, old, new, b, mn); same = bool((mo == mn).all())
    print('%-34s %s %d: memory the same as the game\'s: %s; draws %d, unchanged %d, empty %d, indices %d -> %d, wrong %d, memory taken %x -> %x, %.3f ms' % (label, n, kind, same, T['draws'], T['same'], T['empty'], T['idx'], T['left'], T['wrong'], uo, un, Xn[2] / 3.192e6)); return same, T
s, _ = go('depth', 29, 'switch 0', 0); assert s
s, _ = go('depth', 29, 'switch 4 (models)', 4); assert s
s, _ = go('depth', 30, 'switch 8 (walls)', 8); assert s
s, _ = go('sm', 1, 'switch 1 (depth)', 1); assert s
s, _ = go('sm', 8, 'switch 8 (walls)', 8); assert s
s, _ = go('bsp', 7, 'switch 5 (depth, models)', 5); assert s
s, t = go('depth', 29, 'switch 1', 1); assert not s and t['wrong'] == 0
s, t = go('sm', 1, 'switch 4', 4); assert not s and t['wrong'] == 0
s, t = go('bsp', 0, 'switch 8', 8); assert not s and t['wrong'] == 0
s, t = go('depth', 29, 'smallest draw 37 indices', 13, {'h2': 37}); assert t['wrong'] == 0
for z in (0, 0x4000, 0x8000, 0x1c000): s, t = go('depth', 29, 'command memory ends %x behind' % z, 13, {'h3': used + z}); assert t['wrong'] == 0
for z in (0x8000,): s, t = go('bsp', 7, 'command memory ends %x behind' % z, 13, {'h3': used + z}); assert t['wrong'] == 0
print('all right')
