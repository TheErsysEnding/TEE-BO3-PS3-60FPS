"""fpasm.py: writes pixel programs of the graphics chip (counterpart of fpdis.py).
ins('MAD', 'R2.xyz', 'R2', '-R3.w', (1, 2, 0, 0)) -> one instruction; prog([...]) -> bytes as they lie in the chip's memory, the last instruction gets the end mark.
Names: R0.. (32 bit), H0.. (16 bit), COL0 COL1 TEX0.. (interpolated inputs), a tuple = numbers built into the program, '-' in front, |x| around, .xyzw behind.
Options: p=1 16-bit arithmetic, p=2 fixed point, sat=1, sc=1 (x2) 2 (x4) 3 (x8) 5 (/2) 6 (/4) 7 (/8), tex=unit, cc=1 writes the condition, no=1 no target, cond=('NE', 'xxxx'), npc=1 no perspective correction"""
import struct, sys; sys.path.insert(0, '@BO3@/src')
from fpdis import OP, IN, X
CO = {n: i for i, n in enumerate(['FL', 'LT', 'EQ', 'LE', 'GT', 'NE', 'GE', 'TR'])}
swp = lambda x: x >> 16 | (x & 0xffff) << 16
fw = lambda v: swp(struct.unpack('>I', struct.pack('>f', v))[0])
def src(s):
    """(word without the upper bits, absolute, input number or None, numbers or None)"""
    if isinstance(s, tuple) and not isinstance(s[0], str): n = tuple(float(v) for v in s); n += (0.,) * (4 - len(n)); return 2 | 0xe4 << 9, 0, None, n
    if isinstance(s, tuple): w, a, i, _ = src(s[0].replace('.', 'R0.', 1)); return w & ~3 | 2, a, None, tuple(float(v) for v in s[1]) + (0.,) * (4 - len(s[1]))   # ('-.xxxx', (numbers))
    neg = s[0] == '-'; s = s.lstrip('-'); ab = s[0] == '|'; s = s.strip('|'); r, _, sw = s.partition('.'); sw = sw or 'xyzw'; sw = sw * 4 if len(sw) == 1 else sw + sw[-1] * (4 - len(sw)); w = sum(X.index(c) << 9 + 2 * i for i, c in enumerate(sw)) | neg << 17
    if r in IN: return w | 1, ab, IN.index(r), None
    return w | int(r[1:]) << 2 | (r[0] == 'H') << 8, ab, None, None
def ins(op, dst, *S, p=0, sat=0, sc=0, tex=0, cc=0, no=0, cond=('TR', 'xyzw'), npc=0):
    r, _, m = dst.partition('.'); m = m or 'xyzw'; o = OP.index(op); d = (o & 63) << 24 | p << 22 | tex << 17 | sum(1 << 9 + X.index(c) for c in m) | cc << 8 | (r[0] == 'H') << 7 | int(r[1:]) << 1 | no << 30 | sat << 31
    s = [0xe4 << 9 | 0, 0xe4 << 9, 0xe4 << 9]; ab = [0, 0, 0]; K = None; at = None
    for k, q in enumerate(S):
        s[k], ab[k], a, c = src(q)
        if a is not None: assert at in (None, a), 'only one input per instruction'; at = a
        if c is not None: assert K in (None, c), 'only one set of numbers per instruction'; K = c
    if at is not None: d |= at << 13
    w = [d, s[0] | ab[0] << 29 | CO[cond[0]] << 18 | sum(X.index(c) << 21 + 2 * i for i, c in enumerate(cond[1])), s[1] | ab[1] << 18 | sc << 28, s[2] | ab[2] << 18 | 0x3fe00000 & ~(1 << 18) | npc << 31]
    return [w, K]
def prog(L):
    o = b''
    for n, (w, K) in enumerate(L):
        w = [w[0] | (n == len(L) - 1)] + w[1:]; o += struct.pack('>4I', *[swp(x) for x in w])
        if K: o += struct.pack('>4I', *[fw(v) for v in K])
    return o
if __name__ == '__main__':
    from fpdis import dec
    P = prog([ins('TEX', 'H0', 'TEX0'), ins('MOV', 'R2', 'TEX0'), ins('MAD', 'R2.xyz', 'R2', '-R3.w', '|H6|'), ins('MUL', 'H4.w', 'R2.x', (1, 2, 3, 4), p=1, sc=1, sat=1), ins('MAD', 'R1.xy', 'R2', ('.xyzz', (.5, 2)), ('-.zwzz', (.5, 2))), ins('NRM', 'H2.xyz', 'H2', p=1), ins('MOV', 'H0', 'H0', cond=('NE', 'xxxx'))]); print('\n'.join(dec(P)[0]))
    b = open('@BO3@/build/fp_31c7840.bin', 'rb').read(); print('%s | %s' % (b[:16].hex(' ', 4), prog([ins('TXL', 'H0.w', 'TEX0.zyxx', ('.xxxx', (0, 0, 0, 0)), npc=1)])[:16].hex(' ', 4)))
    b = open('@BO3@/build/fp_31dc980.bin', 'rb').read(); print('\n'.join(dec(b)[0])); print(b[:32].hex(' ', 4))
