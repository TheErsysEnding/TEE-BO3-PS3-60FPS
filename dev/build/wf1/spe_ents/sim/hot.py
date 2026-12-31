"""hot.py prog lo hi [min]: listing of a part of an old program with counts and cycles of the last profile (out/spuprof.txt)"""
import sys; P = {int(l.split()[0], 16): (int(l.split()[1]), int(l.split()[2])) for l in open('@BO3@/build/wf1/spe_ents/sim/out/spuprof.txt')}; lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16); mn = int(sys.argv[4]) if len(sys.argv) > 4 else 0; last = None; row = []
for l in open(__import__('os').path.exists('@BO3@/build/wf1/spe_ents/spe/%s.s' % sys.argv[1]) and '@BO3@/build/wf1/spe_ents/spe/%s.s' % sys.argv[1] or '@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % sys.argv[1]):
    if ':' not in l: continue
    try: a = int(l.split(':')[0], 16)
    except ValueError: continue
    if not lo <= a < hi: continue
    n, c = P.get(a, (0, 0))
    if n < mn: last = None; continue
    t = l.split(':', 1)[1].split('#')[0].strip()
    if n != last: row and print(' | '.join(row)); row = []; print('[%x] x%d' % (a, n)); last = n
    row.append('%s%s' % (t, '{%.1f}' % (c / n) if n and c / n > 2 else ''))
    if len(row) == 6: print(' | '.join(row)); row = []
row and print(' | '.join(row))
