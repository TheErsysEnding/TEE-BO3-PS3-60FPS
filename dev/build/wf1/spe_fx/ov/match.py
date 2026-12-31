"""match.py prog: where are the places and the functions / variables of fx_update_portalled in another effect program (same code, other addresses)"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); from places import P
D = '@BO3@/build/wf1/spe_fx/spe/'
def words(n): b = open(D + n + '.bin', 'rb').read(); return struct.unpack('>%dI' % (len(b) // 4), b[:len(b) & ~3])
def msk(w):
    o9, o7 = w >> 23, w >> 25
    if o9 in (0x64, 0x66, 0x60, 0x62, 0x40, 0x42, 0x44, 0x46, 0x67, 0x47, 0x61, 0x41): return ~(0xffff << 7) & 0xffffffff
    if o7 in (8, 9): return ~((0xffff << 7) | (3 << 23) | 0x7f) & 0xffffffff
    if o7 == 0x21: return ~(0x3ffff << 7) & 0xffffffff
    return 0xffffffff
def find(R, W, i, lo, hi):
    """places in W that look like R[i-lo:i+hi]"""
    k = [(j, msk(R[i + j])) for j in range(-lo, hi)]; first = next(j for j, m in k if m == 0xffffffff); r = []
    for x in range(lo, len(W) - hi):
        if W[x + first] == R[i + first] and all((W[x + j] ^ R[i + j]) & m == 0 for j, m in k): r.append(x)
    return r
def tgt(W, i):
    w = W[i]; v = w >> 7 & 0xffff; v -= (v >> 15) << 16; return 0x4000 + 4 * (i + v)
if __name__ == '__main__':
    R = words('fx_update_portalled')
    for n in sys.argv[1:]:
        W = words(n); print(n)
        for pl in P['fx_update_portalled']['places']:
            i = (pl[0] - 0x4000) // 4; res = None
            for lo, hi in ((24, 24), (12, 24), (4, 40), (0, 24), (12, 12), (8, 8), (0, 12)):
                r = find(R, W, i, lo, hi)
                if len(r) == 1: res = (lo, hi, r); break
                if r and res is None: res = (lo, hi, r)
            if not res: print('  %x %s %s: not there' % (pl[0], pl[1], pl[2])); continue
            print('  %x %s %s: window %d+%d: %s' % (pl[0], pl[1], pl[2] if type(pl[2]) is str else '%x' % pl[2], res[0], res[1], ' '.join('%x%s' % (0x4000 + 4 * x, ' (calls %x)' % tgt(W, x) if W[x] >> 23 == 0x66 else '') for x in res[2])))
        for nm, a in (('heap/heapend user 19348', 0x19348), ('sys reader 14370', 0x14370), ('portal 13fb8', 0x13fb8), ('get and wait 19840', 0x19840), ('end of memcpy 5270', 0x5270)):
            i = (a - 0x4000) // 4; r = find(R, W, i, 0, 40); print('  %s: %s' % (nm, ' '.join('%x' % (0x4000 + 4 * x) for x in r)))
            for x in r[:1]:
                q = []
                for j in range(0, 160):
                    if W[x + j] >> 23 in (0x67, 0x47): q.append('%x:%x' % (tgt(R, i + j), tgt(W, x + j)))
                    if msk(R[i + j]) & (W[x + j] ^ R[i + j]): break
                print('      variables portalled:here', ' '.join(q))
