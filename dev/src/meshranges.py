"""Memory ranges with the model data of one step's draw calls: meshranges.py name [step] -> prints arguments for cmdscan.py take"""
import sys; sys.path.insert(0,'@BO3@/src')
from cmddraw import *
def ranges(name, step=17, gap=0x8000):
    m = Mem(name); R = []
    for d in draws(m, step):
        g = d['G']
        if not g.get(0x1820, 0) & 1: continue
        ia = m.base + g[0x181c] + 2 * d['first']; R.append((ia, ia + 2 * d['n']))
        for x in d['ext']: R.append((x, x + 0x1000))
        if g.get(0x1740 + 56, 0) >> 4 & 15 and g[0x1680] >> 31: p = m.base + (g[0x1680] & 0x7fffffff); w = m.base + (g[0x1680 + 56] & 0x7fffffff); R.append((p, w + 0x8000))
    R.sort(); M = []
    for a, b in R:
        a &= ~15; b = b + 15 & ~15
        if M and a <= M[-1][1] + gap: M[-1][1] = max(M[-1][1], b)
        else: M.append([a, b])
    return M
if __name__ == '__main__':
    M = ranges(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 17); print(' '.join('%x %x' % (a, b - a) for a, b in M)); print(len(M), 'Bereiche', sum(b - a for a, b in M), 'Byte', file=sys.stderr)
