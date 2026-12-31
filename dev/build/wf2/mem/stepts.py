"""stepts.py scene rounds what ... [stay] [now]: exact time of the graphics chip per drawing step (the chip's own time stamps, scatter about 0.003 ms) in a scene frozen
with the pause menu (scenes as in pausgpu.py).  what = names of the sets below or "name=command,command".  The first variant is the base.
stepts.py list            prints the sets and their commands (offline)
stepts.py reports file    in the frozen scene 0: saves the results of the 2500 visibility reports into a file (which conditional draws are left out)
Every variant writes ALL words of its set, so the order of the variants does not matter; at the end the first variant (the original words) is written again.
Test switches only, the picture is wrong meanwhile in the sets tex, prog (not in the set cond).
  cond  normal | cond_aus: every draw is drawn, no conditional rendering | bericht_aus: also no visibility reports in the depth pass
  grenze  gN: visibility report and condition only for draws of level surfaces with more than N triangles (both jobs keep to the same rule, models keep their conditions); the picture stays the same
  tex   lod1/2/4: material textures 1, 2, 4 mip levels smaller | aniso1: no anisotropy | mipnah: no blending between two mip levels | punkt: nearest pixel, 4 levels smaller, no anisotropy (textures cost next to nothing)
  prog  prog1: every pixel program with patched numbers (steps 14 to 36) is one instruction, prog1lod4: this and small textures (must be the same)"""
import sys, re, time
P = {'lit': 0xb81e80, 'bsp': 0xba2500, 'static': 0xbb4a80, 'depth': 0xbc8280, 'patch': 0xbe8680}
IO = [(P['lit'] + 0x7bc8, 0x60900016), (P['bsp'] + 0x7d30, 0x60900017), (P['static'] + 0x9328, 0x60900017), (P['depth'] + 0x4028, 0x60900017)]     # iohl rX,0x2000: low half of the filter word, bits 0 to 12 = LOD bias in 1/256
TB = [P['lit'] + 0x205e0, P['bsp'] + 0x124e0, P['static'] + 0x137a0, P['depth'] + 0x15e80]                    # sampler tables of the draw programs: 3 words mip filter, 1 free, 4 words anisotropy/mag/min
OT = [0, 2, 4, 0, 0x00020202, 0x00000101, 0x00000202, 0x00010202]
CO = [P['bsp'] + 0x11da8, P['static'] + 0x12f88, P['lit'] + 0x1fce8, P['depth'] + 0x15578]                    # header of SET_RENDER_ENABLE in the command table of each program
RE = [(P['depth'] + 0x15580, 0x00041800), (P['depth'] + 0x15590, 0x000417c8)]                                 # GET_REPORT, CLEAR_REPORT_VALUE of the depth pass
NOP = 0x00040100
def lod(n): return {a: o + (n << 15) for a, o in IO}
def tab(mip=4, f=None): return {t + 4 * i: v for t in TB for i, v in enumerate([0, 2, mip, 0] + (f or OT[4:]))}
def ws(*d): r = {}; [r.update(x) for x in d]; return r
CON = {a: 0x00041e98 for a in CO}; COFF = {a: NOP for a in CO}; REP = dict(RE); ROFF = {a: NOP for a, _ in RE}
PR = {P['patch'] + 0xb24: 0x1813e6cc, P['patch'] + 0xb2c: 0x0400664a}; PR1 = {P['patch'] + 0xb24: 0x41017a4a, P['patch'] + 0xb2c: 0x608800ca}      # ilhu/iohl $74 = 02f41001: the game's own program of the depth pass (MOV R0,1)
FA = [(P['depth'] + 0xbd8, 0x12000f17), (P['lit'] + 0x1aa8, 0x12000e15), (P['bsp'] + 0x1240, 0x12000f17)]      # function that writes one draw of joined surfaces: +18 ori $83,$7,0 (number of the report), +3c a branch hint
GOFF = ws(*[{a + 0x18: 0x040003d3, a + 0x3c: h} for a, h in FA])
def gr(n): return ws(*[{a + 0x18: 0x5c000353 | n << 14, a + 0x3c: 0x5934c3d3} for a, h in FA])                    # clgti $83,$6,n; orc $83,$7,$83: number -1 for n triangles or fewer
A1 = [0x00000202, 0x00000101, 0x00000202, 0x00000202]; PT = [0x00000101] * 4
SETS = {
 'cond': [('normal', ws(CON, REP)), ('cond_aus', ws(COFF, REP)), ('bericht_aus', ws(COFF, ROFF)), ('nur_bericht_aus', ws(CON, ROFF))],
 'grenze': [('normal', GOFF)] + [('g%d' % n, gr(n)) for n in (4, 12, 24, 64, 511)],
 'tex': [('normal', ws(lod(0), tab())), ('lod1', ws(lod(1), tab())), ('lod2', ws(lod(2), tab())), ('lod4', ws(lod(4), tab())), ('aniso1', ws(lod(0), tab(4, A1))), ('mipnah', ws(lod(0), tab(2))), ('aniso1_mipnah', ws(lod(0), tab(2, A1))), ('punkt', ws(lod(4), tab(2, PT)))],
 'prog': [('normal', ws(PR, lod(0))), ('prog1', ws(PR1, lod(0))), ('prog1lod4', ws(PR1, lod(4)))]}
def cmd(d):
    """code commands, neighbouring words together"""
    o = []; k = sorted(d); i = 0
    while i < len(k):
        j = i
        while j + 1 < len(k) and k[j + 1] == k[j] + 4: j += 1
        o.append('code %x ' % k[i] + ' '.join('%x' % d[x] for x in k[i:j + 1])); i = j + 1
    return '; '.join(o)
ELF = '@BO3@/build/patch/zm_all10.elf'
def offline():
    import struct; E = open(ELF, 'rb').read(0xe00000)
    for n, L in SETS.items():
        print('==', n)
        for a, v in sorted(L[0][1].items()): assert struct.unpack_from('>I', E, a - 0x10000)[0] == v, '%x is %08x, not %08x' % (a, struct.unpack_from('>I', E, a - 0x10000)[0], v)
        for v, d in L: assert set(d) == set(L[0][1]); print('%-16s %3d words changed  %s' % (v, sum(d[a] != L[0][1][a] for a in d), cmd(d)))
SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180), (1400, -5335, 0), (1400, -5335, 90), (857, -5331, 45), (1400, -5335, 270)]
NG = 48; RNG = [(8, 12), (31, 1), (36, 1), (45, 2)]                        # steps whose time stamps are read: first, number
NAME = {8: 'Schatten Sonne', 9: 'Schatten Lampen', 11: '3cd710 a', 12: 'Tiefe', 13: '3c81a0', 14: 'Waffe', 15: 'LIT_BSP Figuren', 16: 'LIT_STATIC', 17: 'LIT Waende', 18: 'LIGHTMAP_BSP', 19: 'LIGHTMAP_STATIC', 31: 'TRANS', 36: 'EMISSIVE_FX', 45: 'Nachbearbeitung', 46: 'Ende 43d278'}
def run(send, f, i, R, V, now, stay, out=print):
    x, y, yaw = SC[i]; K = [k for a, n in RNG for k in range(a, a + n)]; D = {n: [] for n, _ in V}; PER = {n: [] for n, _ in V}
    try:
        if not now:
            import crowd; send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6)
        a = send(f, 'gpu 1; wait 300; r32 c2f41000 4', 12, 1); m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base, rep = int(m[1]), int(m[2], 16); assert base and rep, a
        if any('41017a4a' in c for _, c in V): assert '1e7e7e00 c8001c9d c8000001 c8000001' in a, 'the program for the test prog1 is not at c2f41000: ' + a
        rd = '; '.join('r32 %x %x' % (rep + 16 * (base + s * 2 * NG + 2 * k), 8 * n) for s in range(4) for k, n in RNG)
        for r in range(R):
            L = V if r % 2 == 0 else V[::-1]
            for j in range(0, len(L), 2):
                G = L[j:j + 2]; a = send(f, '; '.join('mark v; %s; wait 450; %s' % (c, rd) for _, c in G), 30, 1, 1.2); B = a.split('mark v')[1:]; assert len(B) == len(G), a[-300:]
                for (n, _), t in zip(G, B):
                    W = {int(q[1], 16): [int(z, 16) for z in q[2].split()] for q in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', t)}; q = {}; st = []
                    for s in range(4):
                        for k0, m_ in RNG:
                            w = W.get(rep + 16 * (base + s * 2 * NG + 2 * k0))
                            if not w or len(w) < 8 * m_: continue
                            for z in range(m_):
                                b, e = w[8 * z] << 32 | w[8 * z + 1], w[8 * z + 4] << 32 | w[8 * z + 5]
                                if b and e > b and e - b < 1e8: q.setdefault(k0 + z, []).append((e - b) / 1e6)
                                if b and k0 + z == 8: st.append(b)
                    st.sort(); per = [(v - u) / 1e6 for u, v in zip(st, st[1:]) if (v - u) / 1e6 < 200]
                    D[n].append({k: sum(v) / len(v) for k, v in q.items()}); PER[n] += [min(per)] if per else []
    finally:
        a = send(f, V[0][1] + '; gpu 0' + ('' if stay else '; pad 150 0008; wait 900') + '; where', 12, 1.5); out(a.strip()[-110:])
    b = V[0][0]; mean = lambda v: sum(v) / len(v); out('Szene %d, ms je Bild und Schritt nach den Zeitstempeln des Chips, %d Durchgaenge; Unterschied zu %s +- Streuung' % (i, R, b)); w = max(16, max(len(n) for n, _ in V) + 1)
    out('  %-18s %8s ' % ('', b) + ' '.join(('%%%ds' % w) % n for n, _ in V[1:]))
    for k in K:
        m0 = [q[k] for q in D[b] if k in q]
        if not m0: continue
        o = []
        for n, _ in V[1:]:
            d = [p[k] - q[k] for p, q in zip(D[n], D[b]) if k in p and k in q]
            if not d: o.append('-'); continue
            e = mean(d); s = (sum((z - e) ** 2 for z in d) / max(1, len(d) - 1) / len(d)) ** .5; o.append('%+.3f +-%.3f' % (e, s))
        out('  %-18s %8.3f ' % (NAME.get(k, str(k)), mean(m0)) + ' '.join(('%%%ds' % w) % z for z in o))
    out('  %-18s %8s ' % ('Bild (Abstand)', '%.2f' % mean(PER[b]) if PER[b] else '-') + ' '.join(('%%%ds' % w) % ('%+.2f' % (mean(PER[n]) - mean(PER[b])) if PER[n] and PER[b] else '-') for n, _ in V[1:]))
def variants(A):
    V = []
    for a in A:
        for v in (SETS[a] if a in SETS else [x for b in a.split(',') for x in SETS[b]] if '=' not in a else [(a.split('=', 1)[0], a.split('=', 1)[1].replace(',', '; '))]): V.append((v[0], cmd(v[1]) if isinstance(v[1], dict) else v[1]))
    return V
if __name__ == '__main__':
    A = sys.argv[1:]; sys.stdout.reconfigure(encoding='utf8', errors='replace')
    if not A or A[0] == 'list': offline(); sys.exit()
    sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
    from remote import send; from ps3 import *
    f = ftp()
    if A[0] == 'reports':
        import crowd; x, y, yaw = SC[0]
        try:
            send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6)
            a = send(f, 'snap 39d50000 18000 38000000 700000 30000000 100000', 60, 2, 3); assert 'snap ok' in a, a; b = get(f, T + 'tee_dump.bin'); open(A[1], 'wb').write(b); print(len(b), 'Byte', A[1])
        finally: print(send(f, 'pad 150 0008; wait 900; where', 12, 1.5).strip()[-110:]); f.quit()
        sys.exit()
    now = 'now' in A; stay = 'stay' in A; A = [a for a in A if a not in ('now', 'stay')]
    for a in A[2:]:                                  # one set after the other: every set has its own base
        run(send, f, int(A[0]), int(A[1]), variants([a]) if '=' not in a else variants([z for z in A[2:] if '=' in z]), now, stay or a != A[-1] and '=' not in a, lambda t: print(t, flush=True)); now = True
        if '=' in a: break
    f.quit()
