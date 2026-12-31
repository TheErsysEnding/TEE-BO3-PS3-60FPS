"""lst.py image.bin|name from to [cols]: compact listing (hints and nops left out with cols > 1)"""
import sys; from spuisa import *
IMG = {'phys': '@BO3@/build/wf1/r2_waitscene/spe_nuge_physics.bin', 'coll': '@BO3@/build/wf1/r2_waitscene/spe_nuge_collision.bin', 'ofl': '@BO3@/build/wf1/r2_waitscene/spe_entity_offload_spu.bin'}
def image(n):
    return open(IMG.get(n, n), 'rb').read()
def show(b, a0, a1, cols=4, w=34, base=0x4000):
    W = words(b); T = {target(dec(x), base + 4 * k) for k, x in enumerate(W) if dec(x).op in BR and target(dec(x), 0) is not None}; L = []
    for a in range(a0, a1, 4):
        i = dec(W[(a - base) >> 2])
        if cols > 1 and i.op in ('nop', 'lnop', 'hbrr', 'hbr', 'hbra'): continue
        L.append('%s%x %s' % ('*' if a in T else '', a, text(i, a)))
    if cols == 1: print('\n'.join(L)); return
    for i in range(0, len(L), cols): print(''.join(('%-' + str(w) + 's') % x for x in L[i:i + cols]).rstrip())
if __name__ == '__main__':
    show(image(sys.argv[1]), int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4]) if len(sys.argv) > 4 else 4)
