"""Load file for the plugin command "load": blocks of address, length, data (length a multiple of 4)"""
import struct, sys; sys.path.insert(0, '@BO3@/src')
# Places of the tools that may be active at the same time in the running game. They must lie behind everything the installed measuring version occupies itself:
# checked against the finished file (BUILD), because on 2026-12-30 the game stood still twice when a tool lay in the data of another one or of the plugin.
# The test build of pred.c needs 7db8 bytes of data and reaches into the place of the recorder, pred.install() therefore refuses it while the recorder runs.
AREA = {'pred': (0x2c96400, 0x4700), 'tl': (0x2c9ab00, 0x4100), 'give': (0x2c9f900, 0x100)}
CODE = {'pred': (0xdcc400, 0x1c00), 'give': (0xdcf800, 0x200), 'tl': (0xdcfa00, 0x200)}
def check():
    import os
    E = open('@BO3@/build/%s.elf' % os.environ.get('BUILD', 'bo3zm18m'), 'rb').read(0x400); S = [struct.unpack_from('>2I6Q', E, 64 + 56 * i) for i in range(2)]
    for T, (t, fl, o, v, p, fs, ms, al), end in ((CODE, S[0], 0xdd0000), (AREA, S[1], 0x2ca0000)):
        for n in [n for n, (x, k) in T.items() if x < v + ms]: del T[n]          # the installed version is there itself (19: the place of pred): this tool cannot be used with it, asking for its place ends with an error
        a = sorted(T.values()); assert a and a[0][0] >= v + ms and a[-1][0] + a[-1][1] <= end and all(x + n <= y for (x, n), (y, m) in zip(a, a[1:])), 'places of the tools overlap: %x' % (v + ms)
check()
def pack(B):
    """B = [(address, bytes)], written in this order"""
    o = b''
    for a, b in B: assert len(b) and len(b) % 4 == 0 and a % 4 == 0, hex(a); o += struct.pack('>II', a, len(b)) + b
    return o
def guard(B):
    """2026-12-30 22:37: a test with 241 programs from d40000 on reached over d65600 (stubs of the measuring version) and the game crashed: never write over them"""
    for a, b in B:
        for x, n in ((0xd15600, 0x80), (0xd65600, 0x80)): assert a + len(b) <= x or a >= x + n, 'block %x + %x would destroy the stubs of the measuring version at %x: too long, split the test' % (a, len(b), x)
    return B
def words(a, *w): return a, struct.pack('>%dI' % len(w), *w)
def load(f, B, secs=40):
    """uploads the blocks and lets the plugin write them; returns its answer"""
    import io, ps3; from remote import send
    d = pack(guard(B)); f.storbinary('STOR ' + ps3.T + 'tee_load.bin', io.BytesIO(d)); r = send(f, 'load', secs, 1.5); assert ' 0 bad' in r and ' %d blocks %d bytes' % (len(B), sum(len(b) for a, b in B)) in r, r
    return r
