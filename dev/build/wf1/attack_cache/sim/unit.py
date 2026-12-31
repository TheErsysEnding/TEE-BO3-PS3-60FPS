"""unit.py mode pictures seed searches sets gap spes jobs: only the search in the list of constant sets, many pictures one after the other (the records of the picture before stay as old content)
mode 0 = original program, 1 = memory of lines (cur/), 2 = like 1, but the three words 1a1a4 1a204 1a22c as in the original"""
import sys; from partest import *
A = [int(x) for x in sys.argv[1:]]; mode = A[0]; OV0 = open(C_ + 'ov.bin', 'rb').read(); assert OV0 == open(H + 'cache2/ov.bin', 'rb').read()
try:
    if mode == 2:
        o = bytearray(OV0)
        for a in (0x1a204, 0x1a22c, 0x1a1a4): o[a:a + 4] = bytes(4)
        open(C_ + 'ov.bin', 'wb').write(o)
    open(C_ + 'run.cfg', 'w', newline='\n').write('ov %d reload 0 log 0 par 5 seed 1 yd 8 break 0\n' % (1 if mode else 0))
    m = pic('fire', nuge=0); m.post('L', ppcrun.lin(H + 'spu/nuge2.so').encode() + b'\0'); m.write(EXT, open(C_ + 'ext.bin', 'rb').read()); m.hook(0x59347c, c='fig_unit', log=False); print('mode', mode, A[1:], flush=True); m.call(0x59347c, *A[1:]); m.close()
finally: open(C_ + 'ov.bin', 'wb').write(OV0)
