"""tallcheck.py elf...: is the memory of lines in the finished programs word for word what was tested?  Which other words of the image differ from the original?"""
import sys, struct, json
class Elf:
    def __init__(s, f):
        s.b = open(f, 'rb').read(); o, = struct.unpack_from('>Q', s.b, 32); n, = struct.unpack_from('>H', s.b, 56); s.p = []
        for i in range(n):
            t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', s.b, o + 56 * i)
            if t == 1: s.p.append((va, off, fs, ms, fl))
    def off(s, a):
        for va, o, fs, ms, fl in s.p:
            if va <= a < va + fs: return o + a - va
        raise KeyError(hex(a))
    def r(s, a, n): o = s.off(a); return s.b[o:o + n]
    def w(s, a): return struct.unpack('>I', s.r(a, 4))[0]
O = Elf('@BO3@/input/EBOOT.elf'); P = json.load(open('@BO3@/build/wf1/attack_cache/cache2/part.json')); PL = {int(a, 16): (int(o, 16), None if ':' in n else int(n, 16)) for a, o, n in P['parts']['cache']['places']}; ext = open('@BO3@/build/wf1/r2_waitscene/cache2/ext.bin', 'rb').read(); A0 = Elf('@BO3@/build/patch/zm_all10.elf')
KEY = O.r(0xda5288, 48)
for f in sys.argv[1:]:
    E = Elf('@BO3@/build/patch/' + f); print('==', f); B = []; i = -1
    while True:
        i = E.b.find(KEY, i + 1)
        if i < 0: break
        B.append(next(va + i - o for va, o, fs, ms, fl in E.p if o <= i < o + fs) - 8)
    for base in B:
        if base + 123776 > 1 << 31 or E.r(base, 4) != O.r(0xda5280, 4): continue
        d = [(a, O.w(a), E.w(base + a - 0xda5280)) for a in range(0xda5280, 0xda5280 + 123776, 4) if O.w(a) != E.w(base + a - 0xda5280)]; D = {a: n for a, o, n in d}
        print('image at %x' % base, '| words different from the original', len(d), '| words of the part missing', [hex(a) for a in PL if (D.get(a) != PL[a][1] if PL[a][1] is not None else a not in D)], '| address words', [(hex(a), hex(D.get(a, 0))) for a in PL if PL[a][1] is None], '| not of the part', [(hex(a), 'LS %x' % (a - 0xda5280 + 0x4000), hex(o), hex(n)) for a, o, n in d if a not in PL])
    i = -1; H = []
    while True:
        i = E.b.find(ext[:64], i + 1)
        if i < 0: break
        H.append(i)
    print('extension found', [(hex(next(va + h - o for va, o, fs, ms, fl in E.p if o <= h < o + fs)), E.b[h:h + len(ext)] == ext) for h in H]); ref = [va + 4 * j for va, o, fs, ms, fl in E.p[:3] for j in range(fs // 4) if E.b[o + 4 * j:o + 4 * j + 4] in [struct.pack('>I', b) for b in B]]
    print('words that hold the address of the image', [hex(x) for x in ref])
