"""noterefs.py: static: which instructions of the four drawing programs touch the notes (absolute, pc relative, or address constant), and all buffers of the local store that the program addresses with constants above its end"""
import struct, sys; sys.path[:0] = ['@BO3@/build/wf2/attack_mat']; A = sys.argv[1:]; sys.argv = sys.argv[:1]; import stores as ST
J = {'depth': (0xbc8280, 89856, (0x19e40, 0x19ee0)), 'bsp': (0xba2500, 75056, (0x16470, 0x16510)), 'sm': (0xbb4a80, 79856, (0x17710, 0x177d0)), 'lit': (0xb81e80, 132704, (0x24570, 0x24640))}
def refs(n):
    ea, ln, _ = J[n]; d = ST.at(ea, ln); w = struct.unpack('>%dI' % (ln // 4), d); R = []
    for i, x in enumerate(w):
        pc = 0x4000 + 4 * i; i16 = (x >> 7 & 0xffff) - ((x >> 7 & 0x8000) << 1); op9 = x >> 23; rt = x & 127
        if op9 in (0x67, 0x47): R.append((pc, 'lqr' if op9 == 0x67 else 'stqr', (pc + 4 * i16) & 0x3fff0, rt))
        elif op9 in (0x61, 0x41 if 0 else 0x61): R.append((pc, 'lqa', (4 * i16) & 0x3fff0, rt))
        elif op9 == 0x41 and 0: pass
        elif x >> 25 == 0x21: R.append((pc, 'ila', x >> 7 & 0x3ffff, rt))
        if op9 == 0x41: pass
    return R, w
if __name__ == '__main__':
    for n in (A[0].split(',') if A else J):
        R, w = refs(n); lo, hi = J[n][2]; print('==', n, 'end of the program %x' % (0x4000 + J[n][1]))
        for pc, op, t, rt in R:
            if lo <= t < hi: print('   %x %-4s r%-3d %x' % (pc, op, rt, t))
        end = 0x4000 + J[n][1]; c = {}
        for pc, op, t, rt in R:
            if op == 'ila' and t >= end - 0x20 and t < 0x3f000: c.setdefault(t, []).append(pc)
        print('   constants behind the program:', ', '.join('%x(%s)' % (t, ' '.join('%x' % p for p in v[:5]) + (' ..' if len(v) > 5 else '')) for t, v in sorted(c.items())))
