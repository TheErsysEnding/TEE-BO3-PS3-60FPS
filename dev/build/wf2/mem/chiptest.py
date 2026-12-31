"""chiptest.py scene rounds set ... : settings of the graphics chip that do NOT change the picture, measured per drawing step with the chip's own time stamps in a frozen scene
(pause menu, scenes as in pausgpu.py).  chiptest.py list = all sets offline.  chiptest.py bild scene name=set:variant = compares the finished 3D picture of a variant with the base bit by bit.
Every variant writes ALL words of its set; at the end the original state is written again and checked.
  reg     registers per pixel program (= how many pixels are in work at the same time, src/spe/fpo_spu.c): at least 8 as in version 19 against 0, 6, 7, 9, 10, 11, 12, 14, 16, 20 (which number is best for each STEP?)
  bank    memory bank of the tile regions of the picture memories (byte 2 of the table e0be80 + 16 * region): two pictures that are read and written at the same time should lie in different banks
          region 9 = 9c0000 + ca0000 (colour correction result, depth copy), 10 = f80000 (scene), 11 = 1260000 (depth), 6 = 520000.. (small pictures of the post-processing), 14 = display. Game: 0, 0, 1, 0, 3
  regs    register 1fe8 (NO_PARANOID_TEXTURE_FETCHES, start value 0) = 1
  packer  register 1fec (SHADER_PACKER): the game switches it on for steps 14 to 36 and off for shadows, depth, copy, post-processing. aus = never on, an = always on
  klar    clear of the scene without the colour (3cec20: f3 -> 03), and clears without the waiting command behind them (4278d8: 0x110 -> NOP)"""
import sys, re, time, struct
AT, PAR, HOOK = 0xd40000, 0x39273000, 0x3c613c; HELP = '7c0802a6 f8010010 f821ff31 f8610070 fb610078 fb810080 fba10088 fbc10090 fbe10098 3fe03927 63ff3000 7bff0020 807f0008 38630001 907f0008 801f0000 2c000001 408200f0 3fc002c8 83dedd80 83be0008 63bd0001 7fc3f378 7fa4eb78 4bbc8449 60000000 7fc3f378 4bbc8365 60000000 3f800198 839c74e4 3b600000 801c0008 7c00e840 4182001c 480000d1 3b7b0001 2c1b1770 4180ffe8 38000003 4800008c 937f000c 3b600010 3b800000 7d7fd82e 2c0bffff 4182006c 557d273e 5569043e 556a673e 5568473e 57ab2036 3d8000e1 398cbe80 7d6b6214 80eb0004 80cb0008 80ab000c 7cc639d6 3cc60001 38c6ffff 54c6001e 38800000 7fa3eb78 4bcf9f35 e8410028 7f9c1b78 7fa3eb78 4bcf9ce5 e8410028 7f9c1b78 3b7b0004 4bffff90 939f0004 38000000 7c0004ac 901f0000 e8610070 eb610078 eb810080 eba10088 ebc10090 ebe10098 382100d0 e8010010 7c0803a6 4b685d6c 3960008d 3860001e 44000002 4e800020'.split()      # c/bank.S: runs in the drawing thread at the start of a picture (bl at 3c613c), waits until the chip is idle, then sets the regions again
REGION = {6: (0, 0, 0), 9: (0, 0, 0), 10: (0, 0, 0), 11: (10, 1, 0), 14: (0, 3, 0x115)}     # compression, bank, first tag as the game sets them (proved with tile_test.py, bank_test.py)
def bank(**k):
    w = [r << 28 | c << 24 | k.get('r%d' % r, o) << 20 | t for r, (c, o, t) in sorted(REGION.items())] + [0xffffffff]; return '; '.join(['w32 %x %x' % (PAR + 16 + 4 * i, x) for i, x in enumerate(w)] + ['w32 %x 1' % PAR])
HELPER = '; '.join('code %x %s' % (AT + 4 * j, ' '.join(HELP[j:j + 24])) for j in range(0, len(HELP), 24)) + '; w32 %x 0; code %x %x' % (PAR, HOOK, 0x48000001 | AT - HOOK)
code = lambda d: '; '.join('code %x %x' % (a, d[a]) for a in sorted(d))
ON = (0x3ce64c, 0x3ced6c, 0x3cf020, 0x3cf300, 0x3cf404, 0x3cf524, 0x3cf670); OFF = (0x3ce534, 0x3cef84, 0x3cf1ec, 0x3cf368, 0x3cf4bc, 0x3cf5fc, 0x3cf7ec)
pk = lambda on, off: code({**{a: 0x38a00000 + on for a in ON}, **{a: 0x38a00000 + off for a in OFF}})
SETS = {   # name: (words that must be there before: address -> value, [(variant, commands)], commands that restore the original state)
 'reg': ({0xdc8404: 1, 0xdc8418: 8}, [('reg8', 'code dc8418 8')] + [('reg%d' % n, 'code dc8418 %x' % n) for n in (0, 6, 7, 9, 10, 11, 12, 14, 16, 20)], 'code dc8418 8'),
 'bank': ({0x3c613c: 0x4bfffd89, 0xd3fff8: 0x7fe00008, 0xd3fffc: 0x7fe00008, PAR: 0, PAR + 16: 0}, [('normal', bank())] + [('r%d_b%d' % (r, b), bank(**{'r%d' % r: b})) for r in (9, 10, 11, 6, 14) for b in range(4) if b != REGION[r][1]], bank() + '; wait 400; r32 %x 4; code %x 4bfffd89; wait 100; ' % (PAR, HOOK) + '; '.join('w32 %x 0' % (PAR + 4 * i) for i in range(10))),
 'regs': ({0x3c5f8c: 0x38a00003, 0x3c5f90: 0x60841d84}, [('para0', 'code 3c5f8c 38a00000 60841fe8'), ('para1', 'code 3c5f8c 38a00001 60841fe8')], 'code 3c5f8c 38a00000 60841fe8; wait 300; code 3c5f8c 38a00003 60841d84'),
 'packer': ({**{a: 0x38a00001 for a in ON}, **{a: 0x38a00000 for a in OFF}}, [('normal', pk(1, 0)), ('packer_aus', pk(0, 0)), ('packer_an', pk(1, 1))], pk(1, 0)),
 'klar': ({0x3cec20: 0x388000f3, 0x4278d8: 0x61260110}, [('normal', code({0x3cec20: 0x388000f3, 0x4278d8: 0x61260110})), ('ohne_farbe', code({0x3cec20: 0x38800003, 0x4278d8: 0x61260110})), ('ohne_warten', code({0x3cec20: 0x388000f3, 0x4278d8: 0x61260100}))], code({0x3cec20: 0x388000f3, 0x4278d8: 0x61260110}))}
SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180), (1400, -5335, 0), (1400, -5335, 90), (857, -5331, 45), (1400, -5335, 270)]
NG = 48; RNG = [(2, 1), (8, 12), (23, 1), (31, 1), (36, 1), (45, 2)]
NAME = {2: '2D (Menue)', 8: 'Schatten Sonne', 9: 'Schatten Lampen', 11: 'Tiefe Waffe', 12: 'Tiefe', 13: '3c81a0', 14: 'Waffe', 15: 'LIT_BSP Figuren', 16: 'LIT_STATIC', 17: 'LIT Waende', 18: 'LIGHTMAP_BSP', 19: 'LIGHTMAP_STATIC', 23: 'Tiefe kopieren', 31: 'TRANS', 36: 'EMISSIVE_FX', 45: 'Nachbearbeitung', 46: 'Ende', 90: 'Loeschen (9..10)', 99: 'Summe der Schritte'}
mean = lambda v: sum(v) / len(v)
def freeze(send, f, i):
    import crowd; x, y, yaw = SC[i]; send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6)
def stamps(t, base, rep):
    """answer -> step -> list of times in ms (one per picture slot), distance of the pictures"""
    W = {int(q[1], 16): [int(z, 16) for z in q[2].split()] for q in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', t)}; q = {}; st = []
    for s in range(4):
        B, E = {}, {}
        for k0, n in RNG:
            w = W.get(rep + 16 * (base + s * 2 * NG + 2 * k0))
            if not w or len(w) < 8 * n: continue
            for z in range(n): B[k0 + z], E[k0 + z] = w[8 * z] << 32 | w[8 * z + 1], w[8 * z + 4] << 32 | w[8 * z + 5]
        o = {k: (E[k] - B[k]) / 1e6 for k in B if B[k] and 0 < E[k] - B[k] < 1e8}
        if B.get(10) and E.get(9) and 0 < B[10] - E[9] < 1e8: o[90] = (B[10] - E[9]) / 1e6
        if all(k in o for k in (8, 12, 15, 17, 45)): o[99] = sum(v for k, v in o.items() if k != 2)
        for k, v in o.items(): q.setdefault(k, []).append(v)
        if B.get(8): st.append(B[8])
    st.sort(); return q, [(v - u) / 1e6 for u, v in zip(st, st[1:]) if (v - u) / 1e6 < 200]
def run(send, f, i, R, name, out=print, only=None):
    old, V, END = SETS[name]
    if name == 'klar' and '003cec20: 38800003' in send(f, 'r32 3cec20 1', 12, 1): old = {**old, 0x3cec20: 0x38800003}; END = code(old)      # version 20 has this word already: it must stay as it is
    V = [v for j, v in enumerate(V) if j == 0 or not only or v[0] in only]; K = [k for a, n in RNG for k in range(a, a + n)] + [90, 99]; D = {n: [] for n, _ in V}; PER = {n: [] for n, _ in V}
    a = send(f, '; '.join('r32 %x 1' % x for x in old), 12, 1)            # check first: when a word is different, nothing at all is written
    for x, v in old.items(): assert '%08x: %08x' % (x, v) in a, 'word %x is not %08x: other version or something else is loaded; nothing was changed\n' % (x, v) + a
    try:
        a = send(f, 'gpu 1; wait 300; ' + '; '.join('r32 %x 1' % x for x in old), 12, 1); m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base, rep = int(m[1]), int(m[2], 16); assert base and rep, a
        if name == 'bank': a = send(f, HELPER + '; wait 200; r32 %x 4; r32 %x 4' % (AT, PAR), 12, 1); assert '%08x: %s' % (AT, ' '.join('%08x' % int(x, 16) for x in HELP[:4])) in a and re.search(r'%08x: 00000000 00000000 0*[1-9a-f]' % PAR, a), 'the helper does not run: ' + a
        rd = '; '.join('r32 %x %x' % (rep + 16 * (base + s * 2 * NG + 2 * k), 8 * n) for s in range(4) for k, n in RNG)
        for r in range(R):
            for n, c in (V if r % 2 == 0 else V[::-1]):
                a = send(f, '%s; wait 450; %smark v; %s' % (c, 'r32 %x 4; ' % PAR if name == 'bank' else '', rd), 30, .7, .8); assert 'TIMEOUT' not in a and 'REFUSED' not in a, a[:900]
                if name == 'bank': assert '%08x: 00000000 00000000' % PAR in a, 'the regions were not set: ' + a[:900]
                q, per = stamps(a.split('mark v')[-1], base, rep); D[n].append({k: mean(v) for k, v in q.items()}); PER[n] += [min(per)] if per else []
    finally:
        a = send(f, END + '; wait 200; ' + '; '.join('r32 %x 1' % x for x in old) + '; gpu 0; where', 14, 1.5); bad = [hex(x) for x, v in old.items() if '%08x: %08x' % (x, v) not in a]; out(a.strip()[-90:]); out('ALL WORDS ARE BACK' if not bad else 'NOT BACK: %s' % bad)
    b = V[0][0]; w = 15; out('%s: scene %d, ms per picture and step (time stamps of the chip), %d rounds; difference to %s +- error' % (name, i, R, b))
    for j in range(1, len(V), 8):
        G = V[j:j + 8]; out('  %-19s %7s ' % ('', b) + ' '.join(('%%%ds' % w) % n for n, _ in G))
        for k in K:
            m0 = [q[k] for q in D[b] if k in q]
            if not m0: continue
            o = []
            for n, _ in G:
                d = [p[k] - q[k] for p, q in zip(D[n], D[b]) if k in p and k in q]
                if not d: o.append('-'); continue
                e = mean(d); s = (sum((z - e) ** 2 for z in d) / max(1, len(d) - 1) / len(d)) ** .5; o.append('%+.3f +-%.3f' % (e, s))
            out('  %-19s %7.3f ' % (NAME.get(k, str(k)), mean(m0)) + ' '.join(('%%%ds' % w) % z for z in o))
        out('  %-19s %7s ' % ('picture (distance)', '%.2f' % mean(PER[b]) if PER[b] else '-') + ' '.join(('%%%ds' % w) % ('%+.2f' % (mean(PER[n]) - mean(PER[b])) if PER[n] and PER[b] else '-') for n, _ in G))
def picture(send, get, f, T, i, name, variant, out=print):
    """base, variant, base, variant: the scene picture f80000 (960x720) of each, compared bit by bit"""
    import numpy as np; old, V, END = SETS[name]; V = dict(V); b = SETS[name][1][0][0]; P = []
    try:
        if name == 'bank': send(f, HELPER + '; wait 200', 12, 1)
        for c in (V[b], V[variant], V[b], V[variant]): a = send(f, c + '; wait 700; snap c0f80000 2d0000', 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(1); d = get(f, T + 'tee_dump.bin'); P.append(np.frombuffer(d[-0x2d0000:], np.uint8).reshape(720, 1024, 4)[:, :960])
    finally: send(f, END + '; wait 200', 14, 1)
    for x, y in ((0, 2), (0, 1), (2, 3), (1, 3)): z = np.abs(P[x].astype(int) - P[y]).max(2); out('%-28s %7d of 691200 pixels differ, more than 2 steps: %d' % ('%s against %s' % tuple((b, variant, b, variant)[q] + ' %d' % (q // 2 + 1) for q in (x, y)), (z > 0).sum(), (z > 2).sum()))
def offline():
    for n, (old, V, END) in SETS.items():
        print('==', n)
        for elf in ('bo3zm19s', 'bo3zm19m'):
            b = open('@BO3@/build/%s.elf' % elf, 'rb').read(0xdc0000); bad = [hex(a) for a, v in old.items() if a < 0xdd0000 and struct.unpack_from('>I', b, a - 0x10000)[0] != v]; print('   old words in', elf, 'fine' if not bad else 'DIFFERENT at %s' % bad)
        for v, c in V: print('   %-12s %s' % (v, c)); assert all(len(x.strip()) < 250 for x in (c + ';' + HELPER + ';' + END).split(';')) and len(c) < 3000
        print('   at the end   ', END)
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
    if not A or A[0] == 'list': offline(); sys.exit()
    sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
    from remote import send; from ps3 import *
    f = ftp(); now = 'now' in A; stay = 'stay' in A; A = [a for a in A if a not in ('now', 'stay')]
    try:
        if A[0] == 'bild':
            if not now: freeze(send, f, int(A[1]))
            for a in A[2:]: s, v = a.split(':'); print(a); picture(send, get, f, T, int(A[1]), s, v)
        else:
            if not now: freeze(send, f, int(A[0]))
            for a in A[2:]: n, _, o = a.partition(':'); run(send, f, int(A[0]), int(A[1]), n, only=o.split(',') if o else None)
    finally:
        if not stay: print(send(f, 'pad 150 0008; wait 900; where', 12, 1.5).strip()[-110:])
        f.quit()
