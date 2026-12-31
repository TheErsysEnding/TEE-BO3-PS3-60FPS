"""near_jobs.py [build]: the two drawing jobs with the list 2 that near.S leaves behind (keys_<snapshot>_<mode>.json from t_near.py) against the recorded order.
Jobs: version 19 (lold19, dold19), with the counters of the movable models as attack_cond repaired them (lc19, dc19), and with order's own index lists in addition, list finished (lcx).
Proof: every draw of the light list appears once in both orders with the same indices, the same state of the chip, the same constants; the condition of a movable surface is the same; the depth list keeps its draws in the same order (the figures are not in it)."""
import sys, struct, json, subprocess, os, collections; import numpy as np; AR = sys.argv[1:]; sys.dont_write_bytecode = True
H = '@BO3@/build/wf2/'; N = H + 'sim/near/'; OUT = N + 'out/'; os.makedirs(OUT, exist_ok=True); W = '@BO3_WSL@/build/wf2/sim/'
if 'build' in AR:
    w = json.load(open(H + 'attack_cond/words.json')); ch = {x: (o, n) for x, o, n in json.load(open(H + 'order/part/out/changes.json'))['r_draw_lit']}
    def conv(prog, name, *sets):
        d = open({'lit19': '@BO3@/build/spe/new/r_draw_lit.bin', 'depth19': '@BO3@/build/spe/new/r_draw_depth.bin'}[prog], 'rb').read(); a = {}
        for s in sets:
            for x, (o, n) in s.items():
                z = struct.unpack_from('>I', d, x)[0]; n = int(n, 16) if isinstance(n, str) else n
                if o == n: continue
                assert x not in a and z == (int(o, 16) if isinstance(o, str) else o), (hex(x), hex(z), o); a[x] = n
        r = subprocess.run([sys.executable, H + 'sim/cond/mkjob.py', prog, name] + ['%x=%08x' % q for q in sorted(a.items())], capture_output=True, text=True); print(name, len(a), 'words', (r.stdout + r.stderr).strip().split('\n')[-1][-80:])
    L, Dp = ({x: (o, n) for x, o, n in w[k]} for k in ('lit', 'depth')); conv('depth19', 'dc19', Dp); conv('lit19', 'lc19', L); conv('lit19', 'lcx', L, ch)
sys.argv = ['x', 'a', 'b', '0']; sys.path.insert(0, H + 'sim/cond'); import cmplist as c
V_ = c.V_; W0 = V_.w; S = (('r20', '1b7e510', 0x1a8ac80, '39d7000c=1'), ('fire', '1b7ef40', 0x1997400, '39d4000c=1'))
def snap(n):
    j = json.load(open('@BO3@/logs/snap/%s/snap.json' % n)); V_.D = '@BO3@/logs/snap/%s/' % n; r = j['regions'][0][2]
    V_.mm = np.memmap(V_.D + (r if isinstance(r, str) and '/' not in r else 'mem.bin'), np.uint8, 'r'); V_.REG = [(int(a, 16), l, o) for a, l, f, o in j['regions']]
FPU = {}
def units(at):
    """texture units that a pixel program reads (chip form: the two halves of every word are exchanged; a constant stands behind the instruction that uses it)"""
    if at not in FPU:
        U = set(); o = at
        for k in range(600):
            w = [(x >> 16 | x << 16) & 0xffffffff for x in struct.unpack('>4I', V_.rd(o, 16))]; op = w[0] >> 24 & 63
            if op in (0x17, 0x18, 0x19, 0x2f, 0x31, 0x33, 0x34, 0x35): U.add(w[0] >> 17 & 15)
            n = 3 if op in (4, 0x2c, 0x2e, 0x1f, 0x36, 0x37, 0x19) else 2 if op in (2, 3, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 0x38) else 1; con = any(w[1 + i] & 3 == 2 for i in range(3)); o += 32 if con else 16
            if w[0] & 1: break
        FPU[at] = frozenset(U)
    return FPU[at]
def vpreads(vp, st):
    """constants that a vertex program reads directly, and whether it reads some with an index register"""
    con = set(); ix = False; k = st; W = []; bits = 0; txl = False
    while 4 * k + 3 in vp:
        w = [vp[4 * k + j] for j in range(4)]; k += 1; W.append(tuple(w)); so = w[1] >> 27; txl |= w[1] >> 22 & 31 == 25; bits |= (1 << (w[3] >> 23 & 31)) if so == 17 else 0; src = [(w[1] & 0xff) << 9 | w[2] >> 23, w[2] >> 6 & 0x1ffff, (w[2] & 0x3f) << 11 | w[3] >> 21]
        if any(x & 3 == 3 for x in src):
            if w[3] & 2: ix = True
            else: con.add(w[1] >> 12 & 0x1ff)
        if w[3] & 1: break
    return frozenset(con), ix, hash(tuple(W)), bits, txl
class Mem2(c.Mem):
    def u(s, a): return 0x20000 if T0 and T0 <= a < T0 + 0x8000 else c.Mem.u(s, a)       # the finished index lists of the figures: here every one is empty
def walk(f, t, fb):
    """draws of a list: indices, registers, all constants, the bone constants loaded last, condition, counter"""
    V_.w = lambda a: 0x20000 if T0 and T0 <= a < T0 + 0x8000 else fb if a == 0xe0be58 else W0(a); m = Mem2(OUT + f); start = V_.w(fb + 0xda2d0 + 128 + 48 * t + 8); Q, _ = c.records(m, t); G = {}; C = {}; T = []; L = []; cond = None; nw = 0; prim = 0; end = None; op = None; vp = {}; at = 0; VR = {}; pal = (); cur = []; REC = {}; prog = 0; num = {}; call = own = 0
    a = V_.w(fb + 0xda2d0 + 128 + 48 * t + 36)
    while a and a in m.P:
        w = struct.unpack('>4I', m.P[a])
        if w[0] >> 24 == 0xc8: a = w[3]; continue
        if w[0] >> 24 != 0xca: break
        n = 32 + 16 * (w[1] >> 8 & 255); q = struct.unpack('>%dI' % (n // 4), m.rd(a, n)); bit = [i for i in range(128) if q[4 + i // 32] >> 31 - i % 32 & 1]; assert len(bit) == w[1] >> 8 & 255, (hex(a), len(bit), hex(w[1])); REC[Q[w[3]]] = (w[2], {i: q[8 + 4 * k:12 + 4 * k] for k, i in enumerate(bit)}); a += n
    def draw(ind):
        nonlocal T, pal, cur
        if cur: pal = tuple(cur); cur = []
        k = (vpv, G.get(0x1ea0, 0))
        if k not in VR: VR[k] = vpreads(vp, k[1])
        L.append(dict(ind=ind, n=sum(x[1] for x in T), st={k: x for k, x in G.items() if k not in c.NO and k != -1}, prim=prim, C=dict(C), pal=pal, own=own, cond=cond, rep=None, ib=G.get(0x181c), pos=len(L), vp=VR[k], fp=units(G[-2][0]) if -2 in G else None)); T = []
    vpv = 0
    for a, me, V in c.walk(m, start, Q):
        if isinstance(me, str): end = me; break
        if me == 0x20001:
            if T0 and T0 <= V[0] < T0 + 0x8000: draw((V[0] - T0,))
            else: call = V[0]
            continue
        if me == 0x20002:       # record for the program patcher: program and the numbers that change; the others stay as the records before it for the same program have set them
            r = REC[V[0]]
            if r[0] != prog: prog = r[0]; num = {}
            num = {**num, **r[1]}; G[-2] = (prog, tuple(sorted(num.items()))); continue
        ni = me >> 16; me &= 0xffff; nw += 1 + len(V)
        if me == 0x1efc:
            for i, v in enumerate(V[1:]):
                C[4 * V[0] + i] = v
                if V[0] < 372: cur.append((4 * V[0] + i, v)); own = call
            continue
        for i, v in enumerate(V):
            q = me + (0 if ni else 4 * i)
            if q == 0x1e9c: at = v * 4; vpv += 1
            elif 0xb80 <= q < 0xc00: vp[at] = v; at += 1
            elif q == 0x1e98: cond = None if v >> 24 == 1 else (v >> 24, (v & 0xffffff) >> 4)
            elif q == 0x17c8: op = len(L)
            elif q == 0x1800:
                if op == len(L) - 1: L[-1]['rep'] = (v >> 24, (v & 0xffffff) >> 4)
            elif q == 0x1824: T.append((G.get(0x181c, 0) + 2 * (v & 0xffffff), (v >> 24) + 1))
            elif q == 0x1808:
                if v: T = []; prim = v
                elif T: draw(tuple(T))
            else: G[q] = v
    return L, nw, end
def tex(d): return d['vp'][4] and not (d['st'].get(0x1ff8) or 0) & d['vp'][3]        # this figure reads its bones out of a picture, not out of the constants
def compare(x, y):
    """what a draw reads: registers (without texture units and vertex streams that its programs do not read), constants, bones; -> (differences, number of left over ones that nobody reads)"""
    D = {}; rest = 0; mask = x['st'].get(0x1ff0, 0xffff)
    for q in set(x['st']) | set(y['st']):
        u, v = x['st'].get(q), y['st'].get(q)
        if u == v: continue
        unit = (q - 0x1a00) >> 5 if 0x1a00 <= q < 0x1c00 else (q - 0x1840) >> 2 if 0x1840 <= q < 0x1880 else None; at = (q - 0x1680) >> 2 if 0x1680 <= q < 0x16c0 else (q - 0x1740) >> 2 if 0x1740 <= q < 0x1780 else None
        if q == 0x1820 and not isinstance(x['ind'][0], tuple): rest += 1; continue       # the finished index list sets the place of the indices itself
        if q == 0x1ff8 and u is not None and v is not None and not (u ^ v) & x['vp'][3] or q == 0x1ff8 and not x['vp'][3] or 0x900 <= q < 0x940 and not tex(x) and not tex(y): rest += 1; continue        # branch bits and the picture for the vertex program: only when it reads them
        if unit is not None and x['fp'] is not None and unit not in x['fp'] or at is not None and not mask >> at & 1: rest += 1
        else: D[hex(q) if q > 0 else q] = (u, v)
    if x['vp'] != y['vp']: D['vertex program'] = 1
    if x['fp'] != y['fp']: D['texture units'] = 1
    con, ix, *_ = x['vp']
    for q in con:
        if any(x['C'].get(4 * q + i) != y['C'].get(4 * q + i) for i in range(4)): D['constant %d' % q] = 1
    if ix and not tex(x) and x['pal'] != y['pal']: D['bones'] = (len(x['pal']), len(y['pal']))
    rest += sum(1 for q in set(x['C']) | set(y['C']) if x['C'].get(q) != y['C'].get(q)); return D, rest
T0 = 0; bad = 0
def say(ok, *a):
    global bad; bad += not ok; print('  ' + ('ok   ' if ok else 'WRONG'), *a)
for s, view, fb, sw in S:
    snap(s); V_.w = W0; r = W0(int(view, 16) + 1904) + 96; p = W0(r); n0 = W0(r + 4); rec = [(W0(p + 8 * i), W0(p + 8 * i + 4)) for i in range(n0)]
    pool = W0(fb + 0xca508); pic = W0(fb + 0xca60c); Hd = pool + 0x36fb00; TB = [(Hd, pic), (Hd + 4, pic), (Hd + 8, 0)] + [(Hd + 128 + 4 * i, W0(fb + 0x85080 + 4 * i)) for i in range(16)] + [(Hd + 192 + 4 * i, W0(fb + 0x85100 + 4 * i)) for i in range(4)]
    sh = 'cd %scond/run || exit 1\n' % W
    for mode in (0, 1, 2):
        K = rec if mode == 0 else [tuple(x) for x in json.load(open(N + 'keys_%s_%d.json' % (s, mode)))]; assert len(K) == n0 and collections.Counter((h & 0x3ffffff, l) for h, l in K) == collections.Counter((h & 0x3ffffff, l) for h, l in rec)
        pk = [sw] + [x for i, (h, l) in enumerate(K) for x in ('%x=%x' % (p + 8 * i, h), '%x=%x' % (p + 8 * i + 4, l))]
        for job, t, more in (('lold19', 2, 0), ('lc19', 2, 0), ('lcx', 2, 1), ('dold19', 29, 0), ('dc19', 29, 0)): sh += 'VIEW=%s POKE=%s /tmp/simcond/%s @BO3_WSL@/logs/snap/%s/mem.bin %snear/out/%s_%s_%d_%d.bin %d | tail -1 | cut -c1-150 | sed "s/^/  %s mode %d: /"\n' % (view, ','.join(pk + (['%x=%x' % x for x in TB] if more else [])), job, s, W, job, s, mode, t, t, job, mode)
    open(OUT + 'run.sh', 'w', newline='\n').write(sh); print(s); q = subprocess.run(['wsl', '-e', 'sh', W + 'near/out/run.sh'], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.rstrip(); print(q if 'show' in AR else '\n'.join('  ' + l.split('Typ')[0].strip() + ' ' + l.split('Takte')[1].split(',')[0] for l in q.split('\n')))
    for job, t in (('lold19', 2), ('lc19', 2), ('lcx', 2), ('dold19', 29), ('dc19', 29)):
        T0 = pool + 0x371b00 if job == 'lcx' else 0; R = {m: walk('%s_%s_%d_%d.bin' % (job, s, m, t), t, fb) for m in (0, 1, 2)}; A, na, ea = R[0]
        for m in (1, 2):
            B, nb, eb = R[m]; key = lambda d: (d['ind'], d['ib'] if len(d['ind']) != 1 or isinstance(d['ind'][0], tuple) else None, d['prim'] if d['n'] else 0, tuple(d['C'].get(x) for x in range(4 * 376, 4 * 380)) if 376 in d['vp'][0] else None, d['cond'], d['rep'], (d['own'] if not tex(d) else None, d['st'].get(0x1680), d['st'].get(-2)) if d['vp'][1] else None); IA = collections.defaultdict(list); [IA[key(d)].append(d) for d in A]; IB = collections.defaultdict(list); [IB[key(d)].append(d) for d in B]
            same = len(A) == len(B) > 0 and {k: len(v) for k, v in IA.items()} == {k: len(v) for k, v in IB.items()}; wrong = rest = moved = 0; ex = []
            if same:
                for k, v in IA.items():
                    for x, y in zip(v, IB[k]):
                        moved += x['pos'] != y['pos']; D, z = compare(x, y); rest += z > 0
                        if D: wrong += 1; ex.append((x['pos'], y['pos'], dict(list(D.items())[:4])))
            say(same and not wrong and ea == eb, '%s list %d mode %d: %d / %d draws (%d figures with bones), the same ones: %s, %d at another place; draws that read another state or constant: %d; with other left over values that they do not read: %d; words %d -> %d; end %s %s' % (job, t, m, len(A), len(B), sum(d['vp'][1] for d in B), same, moved, wrong, rest, na, nb, ea, eb), ex[:3])
print('ALL RIGHT' if not bad else '%d WRONG' % bad)
