"""look.py [fire|r20]: what the whole shortener job made of the records of the effect draws: length of the finished program, registers, marks (z, w of constant 0) for every record; old = marks of the material, new = marks per draw"""
import sys, struct, pickle, collections; H = '@BO3@/build/wf2/attack_sprite/sh/'; sn = sys.argv[1] if len(sys.argv) > 1 else 'fire'
def puts(name):
    b = open(H + '%s_%s.out' % (name, sn), 'rb').read(); o = 0; L = []
    while o < len(b): a, n = struct.unpack_from('>2I', b, o); L.append((a, b[o + 8:o + 8 + n])); o += 8 + n
    return L
def recs(name):
    d = pickle.load(open(H + '%s_%s.pkl' % (name, sn), 'rb')); mem = open(H + '%s_%s.mem' % (name, sn), 'rb').read(); o = 0; rec = None
    while o < len(mem):
        a, n = struct.unpack_from('>2I', mem, o)
        if a <= d['start'] < a + n and n >= 0x80000: rec = mem[o + 8 + d['start'] - a:o + 8 + d['end'] - a]
        o += 8 + n
    o = 0; R = []; cur = {}
    while o < len(rec):
        assert rec[o] == 0xca; cnt, full = rec[o + 6], rec[o + 7]; tp, cmd = struct.unpack_from('>2I', rec, o + 8); mk = int.from_bytes(rec[o + 16:o + 32], 'big'); q = o + 32; hd = rec[o:o + 32]
        if full: cur = {}
        for k in range(128):
            if mk >> (127 - k) & 1: cur[k] = rec[q:q + 16]; q += 16
        R.append((d['start'] + o, full, cnt, tp, cmd, dict(cur), hd)); o = q
    return R, d
for name in ('old', 'off', 'new'):
    P = puts(name); R, d = recs(name); i = 0; T = []
    print('==', name, len(R), 'records')
    for r in R:
        cmd = r[4] & ~0; j = next(j for j in range(i, len(P)) if P[j][0] <= cmd < P[j][0] + max(1, len(P[j][1]))); p = next(P[k] for k in range(j - 1, -1, -1) if P[k][0] >= 0xc0000000); i = j + 1; x, y, z, w = struct.unpack('>4f', r[5][0]); tri = sum(t[0] for t in d['draws'] if t[3] == r[5]); T.append((r, p, P[j]))
        print('record %x complete %d constants %2d template %x command %x | white %g one picture %g w %g | program %4d bytes at %x | command words %s' % (r[0], r[1], r[2], r[3], r[4], y, z, w, len(p[1]), p[0], ' '.join('%x' % v for v in struct.unpack('>%dI' % (len(P[j][1]) // 4), P[j][1]))[:150]))
    pickle.dump(T, open(H + 'made_%s_%s.pkl' % (name, sn), 'wb'))
