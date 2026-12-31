"""between.py rec fromstep: all commands between the end stamp of one step and the first stamp of the next one (names of the methods in hex, values), with draws"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def run(rec, k0, k1, maxl=200):
    """commands between stamp number k0 and stamp number k1 (stamp = 2 * step, + 1 for the end)"""
    m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; on = False; o = []
    for a, me, V in walk(m, H[0]):
        if isinstance(me, str): break
        k = me & 0x1ffff
        if k == 0x1800:
            q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
            if q == k0: on = True
            if on: o.append((a, k, V))
            if q == k1 and on: break
            continue
        if on: o.append((a, k, V))
    return m, o
if __name__ == '__main__':
    m, o = run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])); print(len(o), 'commands', sum(len(v[2]) + 1 for v in o), 'words')
    for a, k, V in o[:int(sys.argv[4]) if len(sys.argv) > 4 else 150]: print('%x %05x %s' % (a, k, ' '.join('%x' % v for v in V[:12]) + (' ..%d' % len(V) if len(V) > 12 else '')))
