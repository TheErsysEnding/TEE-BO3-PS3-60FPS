"""tall.py: words of my parts in the lead's builds zm_talls / zm_tall, and what lies in the dead rest of the four SPE collection functions"""
import struct, json, sys
P = '@BO3@/build/patch/'
def segs(p):
    f = open(p, 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]; R = []
    for i in range(struct.unpack_from('>H', f, 56)[0]):
        t, fl, o, v, q, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, h + 56 * i)
        if t == 1 and ms: R.append((v, f[o:o + fs], ms))
    return R
def rd(S, a, n=4):
    for v, b, ms in S:
        if v <= a < v + len(b): return b[a - v:a - v + n]
E = {n: segs(P + n) for n in ('zm_all10.elf', 'zm_t36s.elf', 'zm_talls.elf', 'zm_tall.elf')}
for a in (0x43ea24, 0x43ea28, 0xe0ce94, 0x28ee30, 0x281e08, 0xd334d8, 0xd632d0, 0xd4a720, 0xd7b9f0, 0x281794, 0x2816b0, 0x2817c4, 0x96ea58, 0x2cc34d8, 0x2cf32d0, 0x2cda720, 0x2d0b9f0):
    print('%7x' % a, {n[3:-4]: (rd(S, a) or b'').hex() for n, S in E.items()})
# dead function bodies: compare all10 and talls
for a in (0xd334d8, 0xd632d0, 0xd4a720, 0xd7b9f0):
    x = rd(E['zm_all10.elf'], a, 0x600); y = rd(E['zm_talls.elf'], a, 0x600); d = [i for i in range(0, min(len(x), len(y)), 4) if x[i:i + 4] != y[i:i + 4]] if x and y else None
    print('%x body differs at' % a, ['%x' % i for i in d][:40] if d is not None else (x is None, y is None))
j = json.load(open(P + 'zm_talls.parts.json')); print([ (n, q.get('at')) for n, q in j['parts'].items()][-40:]); print({k: v for k, v in j.items() if k != 'parts'} if len(str({k: v for k, v in j.items() if k != 'parts'})) < 1500 else list(j))
