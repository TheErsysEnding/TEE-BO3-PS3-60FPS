"""fpx.py: exchanges pixel program templates in the RUNNING game (switchable, for time measurements in a frozen picture).  Steps:
  fpx.py take [n]                      console: reads which templates the picture uses (n = 0: the scene as it stands now, else the first n scenes of pausab.py, frozen one after the other) -> x/live.pkl
  fpx.py list                          PC: the templates in use: number, name, units, instructions, records per picture, kind of culling
  fpx.py make V [V ...]                PC: makes the new versions, every V is one: a.c or a.c+b.c (C files with fp_better, converted with the code of the loader),
                                       or a.py (own function better(t): gets a tpl.Tpl, returns None or (raw program, [(number, 0, [places])], registers));
                                       opt = the optimizer of fpopt with the wrapper for the jumps (all templates it can improve; they may be longer than the old ones here);
                                       'cull:' in front: the program may take it that back faces are removed when all materials of the map say so;
                                       or file.pkl = list of (name, old template, packed, new template or None) made by any other tool;
                                       '@12,40,lit_spec' behind it: only these templates (numbers of the list, or parts of names) -> x/load.pkl
  fpx.py load                          console: puts the new templates into the free ends of some asset pools (nobody uses them until the next map load) and the switch function to AT
                                       c/flat.c is for measuring only: one instruction per program, so 'make c/flat.c@0 c/flat.c@1 ...' tells what single programs cost in the frozen picture
  fpx.py on [version] | off | out      console: switch (version 1 = first V of make); out = old templates back and the pools as they were: ALWAYS before leaving the map
  fpx.py bild                          console, game paused already: pictures old / version 1 / old / version 2 ... / old compared pixel by pixel (logs/shots/fpx_*.png), at the end the old programs are on
  fpx.py cost [n]                      console, all in one go: what do the n templates with the most work cost in scene 0?  take, load, build/wf2/mem/stepts.py with one version per template (that template = one instruction), out
  fpx.py each V [n]                    console, all in one go like cost: what does version V (for example opt) of each of the n templates with the most work bring in scene 0?  One version per template, so good and bad programs show separately
  fpx.py pick n V1 V2 ...              console: like best, but templates that are drawn in different steps are exchanged at the same time (about four times as fast), 4 passes, the old programs measured in between; only the steps of a template count
  fpx.py best n V1 V2 ...              console, all in one go like each, with several versions: which version of each of the n templates with the most work (or: names with commas between, 60c064b3,68540b3a) is the fastest on the chip?  -> x/win.pkl with the winners that save
                                       at least 0.004 ms; `mkrec.py x/win.pkl` makes the part for the patch out of it
  fpx.py offline V ...                 everything without the console, with the snapshot r20c and the PPE interpreter (test of this tool)
Between two versions the switch is `mcall AT version` (0 = the game's own), so for pausab.py:  python src/pausab.py 3 12 "alt=mcall d2e000 0" "neu=mcall d2e000 1"
How it works: the pool entry of a pixel program (16 bytes) is the only place that knows its template.  Only the word with the address is changed (one word, so no job ever sees half of it).  The length only says how much the SPE job fetches: where a new template is longer than the old one the length is raised once at 'load' and stays so for all versions; 'out' puts it back."""
import sys, os, re, struct, pickle, json; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/fpload', '@BO3@/build/wf2/mem']; ARG = sys.argv[1:]; sys.argv = ['x']
from tpl import Tpl; import tpl, numpy as np
W = '@BO3@/build/wf2/fpload/'; X = os.environ.get('FPXDIR', W + 'x/'); AT = int(os.environ.get('FPXAT', 'd2e000'), 16); POOL, NP = 0x13afa40, 2674; PT = 0x14f2780; RECS = [(0x30000000, 0x42000), (0x380f0000, 0x5a0000)]; ROOMT = (5, 10, 3, 6, 4)     # pools with free ends: model meshes, ..., materials
MARGIN = 16                                                 # free items in front of our data that stay as they are, in case the game takes a few
total = lambda h: (h >> 16) + 17 if h >> 15 & 1 else 4 * (h >> 16) + 20
def parse(blocks):
    """{address: bytes} of the pool and the record rooms -> {pool index: [template address, length word, records]}"""
    p = np.frombuffer(blocks[POOL], '>u4').reshape(-1, 4); by = {int(r[1]): i for i, r in enumerate(p) if 0x30000000 <= r[0] < 0x3a000000 and 0x30000000 <= r[1] < 0x3a000000 and not r[3] & 0x80}; U = {}
    for a, _ in RECS:
        w = np.frombuffer(blocks[a], '>u4'); w = w[:len(w) // 4 * 4].reshape(-1, 4)
        for r in w[(w[:, 0] >> 24) == 0xca]:
            i = by.get(int(r[2]))
            if i is not None: U.setdefault(i, [int(p[i][1]), int(p[i][3]), 0])[2] += 1
    return U
def finish(read, U):
    """read([(address, bytes)]) -> [bytes]; adds the bytes of the templates"""
    K = sorted(U); A = [(U[i][0], total(U[i][1]) + 3 & ~3) for i in K]; O = []
    for i, (a, n), b in zip(K, A, read(A)): h = U[i][1]; assert b[0] == 15 and b[3] == h & 127, 'no template at %x' % a; O.append(dict(i=i, addr=a, word=h, n=U[i][2], bytes=b[:total(h)], packed=h >> 15 & 1, nc=h & 127))
    return O
def rooms(read):
    """free ends of the pools: [(from, to, item size)]; only where the free list runs in order up to the end"""
    R = []
    for r in read([(PT + 24 * t, 24) for t in ROOMT]):
        a, s, n, _, _, head = struct.unpack('>6I', r); b, = read([(a, s * n)]); nx = np.frombuffer(b, '>u4').reshape(n, -1)[:, 0] if s % 4 == 0 else None; end = a + s * n; free = set(); q = head
        while q and q not in free: assert a <= q < end and (q - a) % s == 0, 'free list of the pool %x broken' % a; free.add(q); q = int(nx[(q - a) // s])
        k = n
        while k and a + s * (k - 1) in free and int(nx[k - 1]) == (a + s * k if k < n else 0): k -= 1
        if n - k > 2 * MARGIN: R.append((a + s * (k + MARGIN), end, s))
    return R
def useof(L):
    """what the materials of the map promise about every program (bits FPU_... of c/fpt.h, as stage 2 of the loader works them out); only when the running game has the same template at the same place of the pool as the snapshot"""
    from snapmem import Snap; import conv; S = Snap('r20c'); J = conv.uses(S); O = []
    for t in L: p = S.words(POOL + 16 * t['i'], 4); O.append(J.get(POOL + 16 * t['i'], 0) if [int(p[1]), int(p[3])] == [t['addr'], t['word']] and S.rd(t['addr'], len(t['bytes'])) == t['bytes'] else 0)
    print(sum(o >> 1 & 1 for o in O), 'of', len(L), 'programs are only used with back faces removed'); return O
def names(L):
    """name of every template as in the snapshot (the pool index is the same in every session of the same map as far as we saw; '?' when the bytes differ)"""
    from snapmem import Snap; S = Snap('r20c'); O = []
    for t in L: p = S.words(POOL + 16 * t['i'], 4); O.append(S.cs(int(p[0]), 90) if int(p[3]) == t['word'] and S.ok(int(p[1]), len(t['bytes'])) and S.rd(int(p[1]), len(t['bytes'])) == t['bytes'] else '?')
    return O
MEMO = {}
def version(L, v):
    """new template bytes (None = stays) for every template in use"""
    if '|' in v:                                              # several exchanges at the same time: A.pkl@60c064b3|B.pkl@ab85134c
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): P = [version(L, x) for x in v.split('|')]
        return [next((p[k] for p in P if p[k] is not None), None) for k in range(len(L))]
    v, _, only = v.partition('@'); cu = v.startswith('cull:'); v = v[5:] if cu else v; N = names(L); order = sorted(range(len(L)), key=lambda k: -L[k]['n']); rank = {k: r for r, k in enumerate(order)}
    ok = [not only or any(o == str(rank[k]) or not o.isdigit() and o in N[k] for o in only.split(',')) for k in range(len(L))]; print(v, 'with back faces known to be removed' if cu else '', '%d of %d templates' % (sum(ok), len(L)))
    if v.endswith('.pkl'):
        D = {x[-3]: x[-1] for x in pickle.load(open(v if ':' in v else X + v, 'rb')) if x[-1] is not None}; R = [D.get(t['bytes']) if o else None for t, o in zip(L, ok)]; print('   ', sum(r is not None for r in R), 'of them have a new version in the file'); return R
    if v.endswith('.py'):
        import importlib.util as iu; sp = iu.spec_from_file_location('better', v); mo = iu.module_from_spec(sp); sp.loader.exec_module(mo); R = []
        for t, o in zip(L, ok):
            u = Tpl(t['bytes'] + bytes(32), t['packed']); r = mo.better(u) if o else None
            if r: r = build(u, *r); print('   ', 'too long, stays as it was' if r is None or len(r) > len(t['bytes']) else '%d -> %d units' % (u.len, struct.unpack_from('>H', r, 6)[0]))
            R.append(r if r and len(r) <= len(t['bytes']) else None)
        return R
    if (cu, v) not in MEMO: import conv; o = v == 'opt'; C = useof(L) if cu or o else [0] * len(L); MEMO[cu, v] = conv.convert([(t['bytes'], t['packed'], t['nc'], c) for t, c in zip(L, C)], conv.OPT if o else v.replace('+', ' '), conv.OPTF if o else '-O2', tag=os.environ.get('FPXTAG', 'fpx'))
    return [r if o else None for r, o in zip(MEMO[cu, v], ok)]
def build(u, prog, con, regs):
    """whole template with a new program: con = [(number, 0, [places])] in the old order; a number nobody needs: one place = units of the program"""
    b = b''.join(struct.pack('>2B%dH' % len(p), k | s << 7, len(p) - 1, *p) for k, s, p in con); b += bytes(-len(b) % 16); h = bytearray(u.head); h[2] = regs; m = bytearray(prog); assert [c[0] for c in con] == [c[0] for c in u.con]
    if con: h[14] = len(b) // 16 - 1
    for k, s, P in con:
        for q in P: m[16 * q:16 * q + 16] = bytes(16) if 16 * q < len(prog) else b''
    if u.packed: return tpl.write(bytes(h), b, bytes(m))[0]
    struct.pack_into('>H', h, 6, len(m) // 16); return bytes(h) + b + bytes(m)
def flat(L, n, V=None):
    """versions that measure single programs: each exchanges ONE template (against one instruction or against version V); the n templates with the most work (records * units)"""
    V = V or W + 'c/flat.c'
    o = sorted(range(len(L)), key=lambda k: -L[k]['n']); w = lambda r: L[o[r]]['n'] * struct.unpack_from('>H', L[o[r]]['bytes'], 6)[0]; R = sorted(range(len(L)), key=lambda r: -w(r))[:n]; return [V + '@%d' % r for r in R], R
def ranks(L, n):
    """'12' = the 12 templates with the most work, '60c064b3,68540b3a' = these (as far as the picture uses them)"""
    if n.isdigit(): return flat(L, int(n))[1]
    o = sorted(range(len(L)), key=lambda k: -L[k]['n']); N = names(L); return [r for p in n.split(',') for r in range(len(L)) if p in N[o[r]]]
def make(L, V, R):
    V = [q for v in V for q in (flat(L, int(v[5:]))[0] if v.startswith('flat:') else flat(L, int(v.split(':', 2)[1]), v.split(':', 2)[2])[0] if v.startswith('each:') else [v])]; N = [version(L, v) for v in V]; free = [[a + 15 & ~15, e] for a, e, _ in R]; data = []; seen = {}; rows = []; lens = []
    def put(b):
        if b in seen: return seen[b]
        n = len(b) + 31 & ~15                                # the job reads some bytes behind the end
        for q in free:
            if q[0] + n <= q[1]: a = q[0]; q[0] += n; data.append((a, b + bytes(-len(b) % 4))); seen[b] = a; return a
        assert 0, 'the free rooms are full after %d of %d programs: fewer versions, or only some templates (@)' % (len(rows), len(L))
    for t, *n in sorted(zip(L, *N), key=lambda q: -q[0]['n']):
        if any(n):
            rows.append([POOL + 16 * t['i'] + 4, t['addr']] + [t['addr'] if b is None else put(bytes(b)) for b in n]); most = max(len(b) for b in n if b)
            if most > total(t['word']): pk = t['word'] >> 15 & 1; lens.append((POOL + 16 * t['i'] + 12, t['word'], (most - 17 if pk else (most - 20 + 3) // 4) << 16 | t['word'] & 0xffff))
    cols = 1 + len(V); tab = put(struct.pack('>2I', len(rows), cols) + b''.join(struct.pack('>%dI' % (1 + cols), *r) for r in rows)); print(len(rows), 'programs exchanged,', cols - 1, 'versions,', sum(len(b) for _, b in data), 'bytes in', ' '.join('%x..%x' % (a, q[0]) for (a, e, _), q in zip(R, free) if q[0] > a + 15))
    return dict(lens=lens, data=data, tab=tab, rows=rows, cols=cols, used=[(a, q[0], e, s) for (a, e, s), q in zip(R, free) if q[0] > a + 15])
CODE = '''.globl fpx
fpx: lis 4,%d; ori 4,4,%d; rldicl 4,4,0,32
 lwz 5,0(4); lwz 6,4(4); cmplw 3,6; bgelr; mtctr 5; addi 7,6,1; slwi 7,7,2; addi 4,4,8; slwi 3,3,2; addi 3,3,4
1: lwz 8,0(4); lwzx 9,4,3; stw 9,0(8); add 4,4,7; bdnz 1b
 sync; mr 3,5; blr
'''
def code(tab):
    import cload; cload.O = X; p = X + 'fpx.S'; open(p, 'w', newline='\n').write(CODE % (tab >> 16, tab & 65535)); b, y = cload.build([p], AT, (), 'fpx'); assert y['fpx'] == AT; return b
def show(L):
    import fpir; print('  no units instr records  name')
    for r, (t, n) in enumerate(sorted(zip(L, names(L)), key=lambda q: -q[0]['n'])): u = Tpl(t['bytes'] + bytes(32), t['packed']); print('%4d %5d %5d %6d  %s%s' % (r, u.len, len(fpir.dec(u.prog)), t['n'], n, '  (jumps)' if u.head[1] & 8 else ''))
def offline(V):
    sys.path.append('@BO3@/src/ppc'); from snapmem import Snap; import ppcrun
    S = Snap('r20c'); rd = lambda A: [S.rd(a, n) for a, n in A]; U = parse({POOL: S.rd(POOL, 16 * NP), **{a: S.rd(a, n) for a, n in RECS}}); L = finish(rd, U); R = rooms(rd); print(len(L), 'templates in use,', sum(len(t['bytes']) for t in L), 'bytes; free rooms', ' '.join('%x..%x' % r[:2] for r in R), sum(b - a for a, b, _ in R) >> 10, 'KB'); J = make(L, V, R); b = code(J['tab'])
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); m.write(AT, b); pickle.dump(dict(L=L, R=R), open(X + 'offline.pkl', 'wb')); lim = [(a, e) for a, q, e, s in J['used']]
    for x, d in J['data']: assert any(a <= x and x + len(d) <= e for a, e in lim); m.write(x, d)
    for a, o, n in J['lens']: assert m.r32(a) == o; m.w32(a, n)
    m.keep(); old = m.read(POOL, 16 * NP); print(len(J['lens']), 'templates are longer than the old ones')
    for v in list(range(J['cols'])) + [J['cols'], 0]:
        r = m.call(AT, v); assert not r.abi, r.abi; p = m.read(POOL, 16 * NP); bad = 0; q = [0, 0]
        for row in J['rows']:
            i = (row[0] - 4 - POOL) // 16; w = struct.unpack_from('>4I', p, 16 * i); t = Tpl(m.read(w[1], total(w[3])) + bytes(64), w[3] >> 15 & 1); bad += w[1] != row[1 + (v if v < J['cols'] else J['cols'] - 1)] or t.head[0] != 15; q[0] += t.len; q[1] += len(fpir_dec(t.prog))
        ch = sum(old[k:k + 4] != p[k:k + 4] for k in range(0, len(p), 4)); print('version', v, 'returns', r.r3, 'changed words in the pool', ch, 'wrong', bad, 'units', q[0], 'instructions', q[1]); assert v or not ch
def fpir_dec(b): import fpir; return fpir.dec(b)
def console():
    global f, send, get, T, ldfile
    from ps3 import ftp, get, T; from remote import send; import ldfile; f = ftp()
def snap(R):
    """[(address, bytes)] -> [bytes], the drawing thread stands still meanwhile"""
    O = []
    for k in range(0, len(R), 50):
        P = R[k:k + 50]; tot = sum(n for _, n in P); a = send(f, 'snap ' + ' '.join('%x %x' % r for r in P), 90, 1.5, tot / 4e6); assert 'snap ok' in a, a[-300:]; d = get(f, T + 'tee_dump.bin'); i = 64
        for x, n in P: assert struct.unpack_from('>II', d, i) == (x, n), 'dump file out of step'; O.append(d[i + 8:i + 8 + n]); i += 8 + n
    return O
def take(n):
    U = {}; reg = [(POOL, 16 * NP)] + RECS
    if n: import crowd; from pausab_scenes import SC
    for k in range(max(1, n)):
        if n: x, y, w = SC[k % len(SC)]; send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, w, x, y, w), 40, 1.5, 6)
        for _ in range(2):
            u = parse({a: b for (a, _), b in zip(reg, snap(reg))}); print('scene', k, len(u), 'templates')
            for i, r in u.items(): U.setdefault(i, r[:2] + [0])[2] += r[2]
        if n: send(f, 'pad 150 0008; wait 900', 10, 1.5)
    L = finish(snap, U); R = rooms(snap); pickle.dump(dict(L=L, R=R), open(X + 'live.pkl', 'wb')); print(len(L), 'templates in use,', sum(len(t['bytes']) for t in L), 'bytes; free rooms', ' '.join('%x..%x' % r[:2] for r in R), sum(b - a for a, b, _ in R) >> 10, 'KB -> x/live.pkl')
def bild(f, sw, cols):
    from zpic import shot; o = [0] + [q for v in range(1, cols) for q in (v, 0)]; P = []; nm = lambda v: 'new%d' % v if v else 'old'
    try:
        for i, v in enumerate(o): send(f, sw + '%x; wait 700' % v, 20, 1.2); P.append(shot(f, 'fpx_%02d' % i))
        for i in range(len(P)):
            for j in (i + 1, i + 2):
                if j < len(P): d = np.abs(P[i] - P[j]).max(2); d[:250, :300] = 0; d[:140] = 0; d[670:] = 0; print('%-5s %-5s largest %3d, pixels >0: %6d, >2: %6d, >8: %6d' % (nm(o[i]), nm(o[j]), d.max(), (d > 0).sum(), (d > 2).sum(), (d > 8).sum()), flush=True)
    finally: print(send(f, sw + '0; wait 300; where', 15, 1.5).strip()[-120:])
def model(L, V):
    """what fpopt's rules say: {template number: (cycles, units, registers old, cycles, units, registers new)}; static jumps as in the pictures (spot light out, four lamps in)"""
    from chain import fill, ctl; from gaincost import cost; import jres, fpir; R = version(L, V); O = {}; I = []; K = []
    for k, (t, r) in enumerate(zip(L, R)):
        for j, b in enumerate((t['bytes'], r)):
            if b is None: continue
            u = Tpl(b + bytes(32), t['packed']); q = {}
            if u.head[1] & 8: at = {p: c for c, d, P in u.con for p in P}; C = [at[i.cpos] for i in fpir.dec(u.prog) if i.setcc and hasattr(i, 'cpos') and i.cpos in at][:2]; q = {c: bytes(16) if j2 == 0 else bytes.fromhex('00003f80') + bytes(12) for j2, c in enumerate(C)}
            I.append(fill(u, q)); K.append((k, j, u))
    J = [n for n, (k, j, u) in enumerate(K) if u.head[1] & 8]
    for n, (e, b) in zip(J, jres.run([I[n] for n in J]) if J else []): I[n] = b if not e else I[n]
    for (k, j, u), c, p in zip(K, cost(I), I): O.setdefault(k, []).append((c, len(p) // 16, u.head[2]))
    return {k: v[0] + v[1] for k, v in O.items() if len(v) == 2}
SURF = ('Waffe', 'LIT_BSP Figuren', 'LIT_STATIC', 'LIT Waende', 'LIGHTMAP_BSP', 'LIGHTMAP_STATIC', 'TRANS', 'EMISSIVE_FX')     # the steps in which programs with a template draw
def table(out, right=1):
    """output of stepts.py -> {version: {step: ms}}"""
    T = out.split('\n'); h = next(i for i, l in enumerate(T) if re.search(r' normal +[pc]\d+[a-z]? ', l)); V = T[h].split()[1:]; w = (len(T[h]) - 30 + 1) // len(V) - 1; D = {v: {} for v in V}
    for l in T[h + 1:]:
        if not l.startswith('  ') or 'Abstand' in l: continue
        for i, v in enumerate(V):
            m = re.match(r' *([+-]\d+\.\d+)', l[30 + i * (w + 1):30 + i * (w + 1) + w])
            if m: D[v][l[2:20].strip()] = float(m[1])
    return D
def costs(out, L, mod=None):
    """table of stepts.py -> per template: ms in all steps together and in the steps where it matters (minus = the picture is so much faster without its calculation)"""
    D = table(out); o = sorted(range(len(L)), key=lambda k: -L[k]['n']); N = names(L)
    for v in sorted(D, key=lambda v: sum(D[v].values())): k = o[int(v[1:])]; print('%-5s %+.3f ms  %4d units %5d records  %-44s %s%s' % (v, sum(D[v].values()), struct.unpack_from('>H', L[k]['bytes'], 6)[0], L[k]['n'], N[k], ('' if mod is None else 'stays the same  ' if k not in mod else 'model %3d cycles %3d units %2d registers -> %3d %3d %2d  ' % mod[k]), ', '.join('%s %+.3f' % (n, x) for n, x in sorted(D[v].items(), key=lambda q: -abs(q[1]))[:3] if abs(x) > .008)))
    print('all', len(D), 'together %+.3f ms (the raw table is in x/%s.txt)' % (sum(sum(d.values()) for d in D.values()), 'each' if mod is not None else 'cost'))
def where(name):
    """steps of the drawing in which a template matters: pixels x cycles in the recorded pictures frame2 and frame3 (chain.py -> x/pix.pkl); None = not in them"""
    import stepts; h = name.split('#')[-1]; p = {}
    for f in ('frame2', 'frame3'):
        q = W + 'x/%s_rows.pkl' % f
        if f not in MEMO and os.path.exists(q): MEMO[f] = pickle.load(open(q, 'rb'))
        for d in MEMO.get(f, []):
            if d[10].split('#')[-1] == h and d[10].split('/')[-1].split('#')[0] == name.split('/')[-1].split('#')[0]: p[d[1]] = p.get(d[1], 0) + d[0]
    t = sum(p.values()); return {stepts.NAME[int(k)] for k, v in p.items() if v > .02 * t and k.isdigit() and int(k) in stepts.NAME and stepts.NAME[int(k)] in SURF} or None
def pack(L, V, R):
    """columns for 'pick': every column exchanges several templates at once that are drawn in different steps -> [[(rank, version number)]]"""
    o = sorted(range(len(L)), key=lambda k: -L[k]['n']); N = names(L); B = [version(L, v) for v in V]; C = []
    for r in sorted(R, key=lambda r: len(where(N[o[r]]) or SURF)):
        for j in range(len(V)):
            if B[j][o[r]] is None: continue
            st = where(N[o[r]]) or set(SURF); c = next((c for c in C if not c[0] & st), None)
            if c is None: c = [set(), []]; C.append(c)
            c[0] |= st; c[1].append((r, j))
    return [c[1] for c in C]
def pick(out, L, V, R, C, least=.004):
    """table of stepts.py for the columns C -> the fastest version of each template, x/win.pkl; columns nX = the old programs in between"""
    D = table(out); o = sorted(range(len(L)), key=lambda k: -L[k]['n']); N = names(L); B = [version(L, v) for v in V]; win = []; tot = 0; K = list(D); g = {}; dr = {}
    for i, c in enumerate(C):
        n = 'c%d' % i; p = K.index(n); a = next((K[x] for x in range(p - 1, -1, -1) if K[x][0] == 'n'), None); b = next((K[x] for x in range(p + 1, len(K)) if K[x][0] == 'n'), None)
        for r, j in c:
            st = where(N[o[r]]) or set(SURF); u = [D[a].get(x, 0) if a else 0 for x in st]; w = [D[b].get(x, 0) if b else y for x, y in zip(st, u)]; g[r, j] = sum(D[n].get(x, 0) for x in st) - (sum(u) + sum(w)) / 2; dr[r] = max(dr.get(r, 0), sum(abs(x - y) for x, y in zip(u, w)))
    print('ms against the old program, only in the steps where the template is used; in brackets the largest difference of two old measurements beside each other')
    for r in R:
        k = o[r]; q = [g.get((r, j)) for j in range(len(V))]; J = [j for j in range(len(V)) if q[j] is not None]
        if not J: continue
        j = min(J, key=lambda j: q[j]); ok = q[j] <= -max(least, dr[r] / 2)
        print('%-44s %s (%.3f)  %-28s %s' % (N[k], ' '.join('%+.3f' % x if x is not None else '  same' for x in q), dr[r], 'version %d %s' % (j + 1, V[j].split('/')[-1]) if ok else 'the old one stays', '+'.join(sorted(where(N[k]) or ['?']))))
        if ok: win.append((N[k], L[k]['bytes'], L[k]['packed'], B[j][k])); tot += q[j]
    pickle.dump(win, open(X + 'win.pkl', 'wb')); print(len(win), 'winners, together %+.3f ms (one by one) -> x/win.pkl; next: fpx.py make %swin.pkl ... (all together), then mkrec.py' % (tot, X)); return win
def best(out, L, V, R, least=.004):
    """table of stepts.py for several versions per template -> the fastest of each, x/win.pkl. Every version is compared with the measurements of the old programs directly before and behind it (columns nX), and only in the
    steps where the template is used: other steps can jump for reasons of their own (effects of the frozen picture with two states)"""
    D = table(out); o = sorted(range(len(L)), key=lambda k: -L[k]['n']); N = names(L); B = [version(L, v) for v in V]; win = []; tot = 0; C = list(D); print('ms against the old program; in brackets the difference of the two old measurements around it')
    for r in R:
        k = o[r]; st = where(N[k]) or set(SURF); c = ['p%d%s' % (r, chr(97 + j)) for j in range(len(V))]; i = C.index(c[0]) if c[0] in C else 0; pre = next((C[x] for x in range(i - 1, -1, -1) if C[x][0] == 'n'), None); po = 'n%d' % r
        old = {x: ((D[pre][x] if pre else 0) + (D[po][x] if po in D else 0)) / (1 + (po in D)) for x in st}; dr = sum(abs((D[pre][x] if pre else 0) - D[po][x]) for x in st) if po in D else 0
        g = [sum(D.get(n, {}).get(x, 0) - old[x] for x in st) for n in c]; j = min(range(len(V)), key=lambda j: g[j]); ok = g[j] <= -max(least, dr) and B[j][k] is not None
        print('p%-4d %4d units %5d records  %-44s %s (%.3f)  %s  %s' % (r, struct.unpack_from('>H', L[k]['bytes'], 6)[0], L[k]['n'], N[k], ' '.join('%+.3f' % x if B[i][k] is not None else '  same' for i, x in enumerate(g)), dr, 'version %s' % V[j].split('/')[-1] if ok else 'the old one stays', '+'.join(sorted(st)) if len(st) < 5 else ''))
        if ok: win.append((N[k], L[k]['bytes'], L[k]['packed'], B[j][k])); tot += g[j]
    pickle.dump(win, open(X + 'win.pkl', 'wb')); print(len(win), 'winners, together %+.3f ms (one by one) -> x/win.pkl; next: fpx.py make %swin.pkl ... (all together), then mkrec.py' % (tot, X)); return win
def domake(V): Q = pickle.load(open(X + 'live.pkl', 'rb')); J = make(Q['L'], V, Q['R']); J['code'] = code(J['tab']); pickle.dump(J, open(X + 'load.pkl', 'wb')); return Q['L']
def order(a, b, s, end): return np.array([x + s if x + s < end else 0 for x in range(a, b, s)], np.uint32)
if __name__ == '__main__' and ARG:
    c = ARG[0]; NULL = '@BO3@/build/wf2/fpload/c/null.c'
    if c == 'offline': offline(ARG[1:] or [NULL])
    elif c == 'list': show(pickle.load(open(X + ('live.pkl' if os.path.exists(X + 'live.pkl') else 'offline.pkl'), 'rb'))['L'])
    elif c == 'make': domake(ARG[1:] or [NULL])
    elif c == 'best':
        import subprocess; n, V = ARG[1], ARG[2:]; me = [sys.executable, W + 'fpx.py']; call = lambda *a: subprocess.run([*me, *a], check=True); call('take', '1'); L = pickle.load(open(X + 'live.pkl', 'rb'))['L']; R = ranks(L, n); domake([v + '@%d' % r for r in R for v in V]); call('load'); tx = X + 'best.txt'
        try: q = subprocess.run([sys.executable, '@BO3@/build/wf2/mem/stepts.py', '0', '3', 'normal=mcall %x 0' % AT] + [q for i, r in enumerate(R) for q in ['p%d%s=mcall %x %x' % (r, chr(97 + j), AT, i * len(V) + j + 1) for j in range(len(V))] + ['n%d=mcall %x 0' % (r, AT)]], cwd='@BO3@/src', capture_output=True, text=True, encoding='utf8', errors='replace'); open(tx, 'w', newline='\n', encoding='utf8').write(q.stdout + q.stderr)
        finally: call('out')
        best(open(tx, encoding='utf8').read(), L, V, R)
    elif c == 'pick':
        import subprocess; n, V = ARG[1], ARG[2:]; me = [sys.executable, W + 'fpx.py']; call = lambda *a: subprocess.run([*me, *a], check=True); call('take', '1'); L = pickle.load(open(X + 'live.pkl', 'rb'))['L']; R = ranks(L, n); C = pack(L, V, R); domake(['|'.join('%s@%d' % (V[j], r) for r, j in c) for c in C]); call('load'); tx = X + 'pick.txt'; print(len(C), 'columns for', sum(len(c) for c in C), 'versions')
        try: q = subprocess.run([sys.executable, '@BO3@/build/wf2/mem/stepts.py', '0', '4', 'normal=mcall %x 0' % AT] + [q for i in range(len(C)) for q in ['c%d=mcall %x %x' % (i, AT, i + 1)] + (['n%d=mcall %x 0' % (i, AT)] if i % 3 == 2 or i == len(C) - 1 else [])], cwd='@BO3@/src', capture_output=True, text=True, encoding='utf8', errors='replace'); open(tx, 'w', newline='\n', encoding='utf8').write(q.stdout + q.stderr)
        finally: call('out')
        pick(open(tx, encoding='utf8').read(), L, V, R, C)
    elif c in ('cost', 'each'):
        import subprocess; V = ARG[1] if c == 'each' else None; n = int(ARG[1 + (c == 'each')]) if len(ARG) > 1 + (c == 'each') else 40; me = [sys.executable, W + 'fpx.py']; call = lambda *a: subprocess.run([*me, *a], check=True); call('take', '1'); L = domake(['each:%d:%s' % (n, V) if V else 'flat:%d' % n]); call('load'); o = sorted(range(len(L)), key=lambda k: -L[k]['n']); N = names(L); tx = X + c + '.txt'
        try: q = subprocess.run([sys.executable, '@BO3@/build/wf2/mem/stepts.py', '0', '3', 'normal=mcall %x 0' % AT] + ['p%d=mcall %x %x' % (r, AT, i + 1) for i, r in enumerate(flat(L, n)[1])], cwd='@BO3@/src', capture_output=True, text=True, encoding='utf8', errors='replace'); open(tx, 'w', newline='\n', encoding='utf8').write(q.stdout + q.stderr)
        finally: call('out')
        costs(open(tx, encoding='utf8').read(), L, model(L, V) if V else None)
    else:
        console(); sw = 'mcall %x ' % AT
        try:
            if c == 'take': take(int(ARG[1]) if len(ARG) > 1 else 0)
            elif c == 'load':
                J = pickle.load(open(X + 'load.pkl', 'rb')); *B, p = snap([(a, e - a) for a, q, e, s in J['used']] + [(POOL, 16 * NP)]); lens = J.get('lens', [])
                for (a, q, e, s), b in zip(J['used'], B): w = np.frombuffer(b, '>u4'); assert (w[::s // 4] == order(a, e, s, e)).all(), 'the free room %x is not as expected (loaded already? then first: fpx.py out)' % a
                for row in J['rows']: assert struct.unpack_from('>I', p, row[0] - POOL)[0] == row[1], 'the game has other templates now: take and make again'
                for a, o, n in lens: assert struct.unpack_from('>I', p, a - POOL)[0] == o, 'the game has other templates now: take and make again'
                pickle.dump([(a, b[:(q - a + 3) & ~3]) for (a, q, e, s), b in zip(J['used'], B)] + [(a, struct.pack('>I', o)) for a, o, n in lens], open(X + 'old.pkl', 'wb'))
                print(ldfile.load(f, J['data'] + [(a, struct.pack('>I', n)) for a, o, n in lens] + [(AT, J['code'])]).strip()[-90:]); print(send(f, sw + '1; wait 300; r32 %x 4; where' % (J['rows'][0][0] - 4), 15, 1.5).strip()[-200:])
            elif c == 'on': print(send(f, sw + '%x' % int(ARG[1] if len(ARG) > 1 else '1'), 10, 1).strip()[-60:])
            elif c == 'bild': bild(f, sw, pickle.load(open(X + 'load.pkl', 'rb'))['cols'])
            elif c == 'off': print(send(f, sw + '0', 10, 1).strip()[-60:])
            elif c == 'out': print(send(f, sw + '0; wait 500', 10, 1).strip()[-60:]); print(ldfile.load(f, pickle.load(open(X + 'old.pkl', 'rb'))).strip()[-90:])
        finally: f.quit()
