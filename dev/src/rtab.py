"""rtab.py [snap]: the game's table of picture memories (render targets) with the chip's tile and depth-cull regions, read from a memory snapshot (logs/snap/<name>)"""
import sys, json, struct, mmap
S = '@BO3@/logs/snap/%s/' % (sys.argv[1] if len(sys.argv) > 1 else 'r20c'); J = json.load(open(S + 'snap.json')); R = J['regions'] if isinstance(J, dict) else J; F = {}
def rd(a, n):
    for r in R:
        b, l, f, o = (r['addr'], r['len'], r['file'], r['off']) if isinstance(r, dict) else r[:4]
        b = int(b, 16) if isinstance(b, str) else b
        if b <= a and a + n <= b + l:
            if f not in F: F[f] = open(S + f, 'rb')
            F[f].seek(o + a - b); return F[f].read(n)
    raise KeyError(hex(a))
if __name__ == '__main__':
    COMP = {0: 'keine', 7: 'C32 2x1', 8: 'C32 2x2', 9: 'Z32', 10: 'Z32 2x1', 11: 'Z32 2x2'}
    print('Bereiche (Tile): Nr Schalter Kompression Bank Zcull  Zeilenlaenge Hoehe Adresse')
    for i in range(15):
        d = rd(0xe0be80 + 16 * i, 16); p, h, a = struct.unpack_from('>3I', d, 4)
        print('%2d  %d %-8s %d %3d  %5d %5d  %08x  %.2f MB' % (i, d[0], COMP.get(d[1], d[1]), d[2], d[3], p, h, a, p * h / 1048576))
    for i in range(8):
        d = rd(0xe0bf70 + 16 * i, 16) if i < 8 else b''; print('zcull', i, struct.unpack('>4I', d))
    print('Bildspeicher:')
    for i in range(50):
        d = rd(0xe0bff0 + 40 * i, 40); print('%2d' % i, ' '.join('%5d' % x for x in struct.unpack_from('>4H', d)), 'Fmt %2d %2d %d %d' % tuple(d[8:12]), ' '.join('%08x' % x for x in struct.unpack_from('>7I', d, 12)))
