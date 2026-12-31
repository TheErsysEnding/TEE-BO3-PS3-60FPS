"""newmap.py file.S size [file.S size ..]: a new map (or a streamed model) puts another model at the same address. All ordered pairs of real models of the pool (same number of bones) that have the same
check value in the key: ask with model A, then the memory of A gets the contents of B, ask again; right answer = the original.
The check value of a model is taken out of the new code itself: function .key is called for a made-up object with this one model."""
import sys, struct, os, collections; os.environ['BUILD'] = 'bo3zmt35s'; os.environ['OPENBLAS_NUM_THREADS'] = '1'; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src']; import ppcrun
FS = list(zip(sys.argv[1::2], map(int, sys.argv[2::2]))); sys.argv = ['x', '@BO3@/build/wf1/attack_r2_server/t/x']; import partlive as PL
AT, WK = 0xd3ed00, 0x2c96600; m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/fire'); m.quiet(); m.option('strict', 1); m.map(0xd30000, 0x20000)
def st(a): return m.read(a, 64).split(b'\0')[0].decode('latin1')
P = []
for a in range(0x12c71f0, 0x13218f8 + 1, 196):
    w = m.r32(a, 49)
    if w[0] > 0x30000000 and m.mapped(w[0], 64) and w[22] and m.mapped(w[22], 44):
        nb = m.read(a + 188, 1)[0]; nm = st(w[0])
        if nb and nm.isprintable() and len(nm) > 3: P.append((a, nm, nb))
print(len(P), 'models')
m.thread('server'); RO = next(a for a in (m.call(0x5b8b04, e).r3 & 0xffffffff for e in range(1024)) if a and m.read(a + 154, 1)[0] == 1 and m.r32(a + 152) >> 16 == 1); D8 = m.read(RO + 128, 8); m.reset(); SH = 0x40000000; m.map(SH, 0x10000); OB, LI, OUT, KEY = SH + 0x100, SH + 0x300, SH + 0x400, SH + 0x600
LAT = m.read(m.r32(RO + 8) + 4, 2); MASKS = (0x2806831, 1, 0x10); chkoff = 12
for f, size in FS:
    m.reset(); b, sym = PL.build('t_nm', [f], {'WORK': WK}, AT); m.write(AT, b); m.keep()
    def obj(a, nb): o = bytearray(160); struct.pack_into('>I', o, 8, LI); struct.pack_into('>HBB', o, 152, nb, 1, 0); o[128:136] = D8; m.write(OB, bytes(o)); m.write(LI, struct.pack('>I', a) + LAT + bytes(10))
    C = collections.defaultdict(list)
    for a, nm, nb in P:
        obj(a, nb); m.write(KEY, bytes(160)); m.call(sym['.key'], KEY, OB); C[m.r32(KEY + chkoff), nb].append((a, nm, nb))
    PA = [(x, y) for v in C.values() for x in v for y in v if x is not y]; bad = collections.Counter(); ex = []; n = 0
    for x, y in PA:
        m.write(WK, bytes(size)); obj(x[0], x[2]); A0, B0 = m.read(x[0], 196), m.read(y[0], 196)
        def ask(s, k, mk): m.write(OUT, bytes(32)); m.call(sym[s + k], OB, *((mk, OUT) if k == 'geo' else (OUT,))); return m.read(OUT, 24)
        Q = [('hit', 0)] + [('geo', q) for q in MASKS]
        for k, mk in Q: ask('.pb_', k, mk)
        m.write(x[0], B0)
        w0 = 0
        for k, mk in Q:
            g, w = ask('.pb_', k, mk), ask('.o_', k, mk); n += 1
            if g != w: bad[k] += 1; w0 = 1; ex.append((x[1], y[1], x[2], k, hex(mk), 'table ' + g.hex()[:16], 'original ' + w.hex()[:16]))
        m.write(x[0], A0)
    print(f.split('wf1/')[-1], ':', len(PA), 'ordered pairs with the same check value,', n, 'questions, wrong answers', dict(bad) or 0); [print('   ', e) for e in ex[:4]]
m.close()
