"""effects of a snapshot: active list, elements per effect"""
import sys, collections; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
def cs(m, a, n=64):
    b = bytes(m.read(a, n)); return b.split(b'\0')[0].decode('latin1')
def run(snap):
    m = ppcrun.Machine('@BO3@/build/patch/zm_t35s.elf', snap='@BO3@/logs/snap/' + snap); r = m.r32
    S = r(0x16f961c); A = r(S + 0x9c8); a, b = r(A + 0x18), r(A + 0x1c); EF, EL = r(S + 0x8e8), r(S + 0x8ec)
    print(snap, 'S %x A %x effects %x elems %x' % (S, A, EF, EL), 'active', a, b, 'number', b - a, 'other fields', ' '.join('%x' % r(A + i) for i in range(0, 0x30, 4)))
    print(' A+830..', ' '.join('%x' % r(A + 0x830 + i) for i in range(0, 0x40, 4)))
    L = []
    r16 = lambda x: int.from_bytes(bytes(m.read(x, 2)), 'big')
    for i in range(a, b):
        h = r16(A + 0x30 + (i & 0x3ff) * 2); e = EF + h * 32; d = r(e + 0xa0); cnt = []
        for c in range(4):
            x = r16(e + 0xa4 + 2 * c); k = 0
            while x != 0xffff and k < 5000: k += 1; x = r16(EL + x * 16 + 0x80) if c < 3 else 0xffff
            cnt.append(k)
        L.append((i, h, e, d, cnt, r(e + 0xd4), r(e + 0xd8), r(e + 0xdc)))
    return m, S, A, L
if __name__ == '__main__':
    for snap in ('fire', 'r20c'):
        m, S, A, L = run(snap); T = collections.Counter()
        for i, h, e, d, c, x, y, z in L[:12]: print(i, '%x' % e, 'def %x' % d, cs(m, m.r32(d)) if d else '-', c, x, y, z)
        print('sum of elements', [sum(l[4][k] for l in L) for k in range(4)], 'd4', sum(l[5] for l in L), 'd8', sum(l[6] for l in L), 'dc', sum(l[7] for l in L))
