"""markvert.py: the marks that the changed job fx_draw writes into the surfaces against the CORNERS that my changed sprite job makes from the same list (both parts together).  Nothing of the element definitions is asked: only surface -> indices -> corners.
Corner of 40 bytes: words 0..2 place, 4 colour, 5 6 picture coordinates (first and second picture), 9: byte 2 = soft edge, byte 3 (lowest) / others = weight of the second picture (printed, so that one sees which byte moves)"""
import struct, sys, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']; X = '@BO3@/build/wf2/attack_sprite/x/'
from snapmem import Snap
def rd(f):
    b = open(X + f, 'rb').read(); o = 0; L = []
    while o < len(b): a, n = struct.unpack_from('>2I', b, o); L.append((a, b[o + 8:o + 8 + n])); o += 8 + n
    return L
for sn, sf, jf in (('fire', 'new_fire.out', ('ch_A.out', 'ch_B.out')), ('r20', 'new_r20.out', ('ch_C.out',))):
    S = Snap(sn); FE = S.u32(0xe0be58); SU = {(a - FE - 0x40000) // 16: d for a, d in rd(sf) if FE + 0x40000 <= a < FE + 0x44000 and len(d) == 16}; M = {}; V = []
    LS = [struct.unpack('>4I', d) for a, d in rd(sf) if 0x16b0890 <= a < 0x16b4890 and len(d) == 16]
    for f in jf:
        for a, d in rd(f):
            for k, x in enumerate(d): M[a + k] = x
            if len(d) == 160: V.append(a)
    get = lambda a, n: bytes(M[a + k] for k in range(n)) if all(a + k in M for k in range(n)) else None
    first = next(e for e in LS if e[1] >> 28 == 0xc); q = get(first[1], 12); n0 = struct.unpack('>6H', q); VB = V[0] - 40 * min(n0); print(sn, 'surfaces', len(SU), 'list entries', len(LS), 'corners of', len(V), 'sprites; first index numbers', n0, 'first corner block %x -> base %x' % (V[0], VB))
    C = collections.Counter(); bad = collections.Counter(); H = collections.defaultdict(collections.Counter); none = 0; seen = 0
    for i, d in sorted(SU.items()):
        t, a, ao, ac = struct.unpack('>IIHH', d[:12]); mk = d[15]; W = []
        if get(a, 2) is None: none += 1; continue                              # trails, models: not made by this job
        for k in range(3 * t):
            z = get(a + 2 * k, 2); v = struct.unpack('>H', z)[0]; c = get(VB + 40 * v, 40); assert c, (hex(a), v); W.append(c)
        seen += t // 2; w9 = [struct.unpack_from('>I', c, 36)[0] for c in W]; soft = any(x >> 8 & 255 for x in w9); C['%02x' % mk] += 1
        same = all(c[20:24] == c[24:28] for c in W)                            # both picture coordinates the same: one picture
        for b in range(4): H['%02x' % mk][b, 'not 0' if any(x >> (24 - 8 * b) & 255 for x in w9) else '0'] += 1
        H['%02x' % mk]['second picture at the same place' if same else 'second picture elsewhere'] += 1
        if mk & 0x20 and soft: bad['marked hard, but a corner asks for a soft edge'] += 1
        if not mk & 0x20 and not soft: bad['(no mistake) soft form although no corner asks for it'] += 1
    print('  surfaces of sprites', seen, 'sprites in', sum(C.values()), 'surfaces, not made by this job', none, '| marks', dict(C)); [print('   mark', k, dict(v)) for k, v in sorted(H.items())]; print('   ', dict(bad))
