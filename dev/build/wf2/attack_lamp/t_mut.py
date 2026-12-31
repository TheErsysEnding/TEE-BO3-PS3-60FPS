"""t_mut.py: deliberate mistakes in keep.c, each built and run through short tests; every mistake must be found, the right version must pass all of them"""
import os, sys, json, struct, random; os.environ.setdefault('BUILD', 'bo3zmt35s'); ARG = sys.argv[1:]
import world; from world import *; from t_fix import ents; from t_list import walk, vp_reads
sys.path[:0] = ['@BO3@/src']; import partlive
KD = os.environ.get('KDIR', '@BO3@/build/wf2/attack_lamp/part/'); SRC = open(KD + 'keep.c', encoding='utf8').read(); M = [
 ('only the first block of a chain', "for (k = 0; (j = p[0]) != 0; k++) {", "for (k = 0; (j = p[0]) != 0 && !k; k++) {"),
 ('only the first part of a movable thing', "for (p += 9; k; k--, p += 9) {", "for (p += 9, k = 1; k; k--, p += 9) {"),
 ('last word of a part not compared', "for (j = 0; j < 9; j++) h = add(h, p[j]); }", "for (j = 0; j < 8; j++) h = add(h, p[j]); }"),
 ('compared with the last picture, not with the last drawing', "    if (keep) W[1]++;\n", "    if (keep) { W[1]++; if (ok) for (j = 0, p = (const u32 *)l.t, q = (u32 *)s->l.t; j < 3 * l.nb; j++) q[j] = p[j]; }\n"),
 ('a picture left out is not noticed', "if (s->pic + 1 != pic) s->ok", "if (0) s->ok"),
 ('a picture without a list is not noticed', "if (!list) ok = 0, s->cnt[3]++;", "if (!list) s->cnt[3]++;"),
 ('a list cut short is not noticed', "{ if (w > R(0x1b7e508)) return 1; }", "{ }"),
 ('a list cut short is not noticed when its block is in use again', "> 0x2ff0) k = 4;", "> 0x4ff0) k = 4;"),
 ('programs that are made anew are allowed', "if (fresh(v, po)) break;", "if (0) break;"),
 ('the finished list is never read again', "#define EVERY 64 ", "#define EVERY 1000000 "),
 ('first words of the lamp record left out', "for (j = 0; j < 58; j += 2) h = turn", "for (j = 2; j < 58; j += 2) h = turn"),
 ('place of the eye forgotten', "((const float *)p)[3] + eye[k]", "((const float *)p)[3]"),
 ('tolerance 16 times larger', "far.u = 0x3b800000", "far.u = 0x3d800000"),
 ('half a mark is enough for the short lists', "R(p + 4) == 0x5a7e11b0 && ", ""),
 ('switch of the job (word 8) forgotten', ", rec[8]);", ", 0);"),
 ('trusted at once when the list of this picture was read', "keep = !mine,", "keep = 1,"),
 ('the drawing of the refresh is trusted without reading', "if (keep && turn) keep = 0, ok = 1, why = 2;", "if (keep && turn) keep = 0, why = 2;"),
 ('surface of a thing with bones not compared', "h = mix(add(add(hi, lo >> 16), p[1])); id += h;\n            for (x = 0;", "h = mix(add(hi, lo >> 16)); id += h;\n            for (x = 0;"),
 ('one number of the turn of a bone not compared', "r = add(add(add(r, p[0]), p[1]), p[2]);", "r = add(add(r, p[0]), p[1]);"),
 ('things with bones: order of the keys instead of their sum', "if (used >> j & 1 || a->set[i].id != b->set[j].id || a->set[i].nb != b->set[j].nb) continue;", "if (j != i || a->set[i].nb != b->set[j].nb) continue;"),
 ('a list with other commands is trusted without a look at its programs', "else if (k > 1) keep = 0, ok = 1, why = 6, s->cnt[1]++;", "else if (k > 1) { keep = 0; why = 6; s->cnt[1]++; ok = 1; if (k == 2 && mine) ok = 2, s->sig = sig, s->age = EVERY - FIRST; }"),
 ('place of a short list not in the sum', "if ((j = inside(v, R(a + 4) & 15, po)) && !shortlist(v, j)) break; }", "if ((j = inside(v, R(a + 4) & 15, po))) { if (!shortlist(v, j)) break; a += 4 * n; continue; } }"),
 ('only the first command memory is known', "v - po[1] < POOL ? po[1] : 0; }", "0; }"),
 ('only the second command memory is known', "v - po[0] < POOL ? po[0] : v - po[1]", "v - po[1]"),
 ('the mark is looked for in the first memory only', "!shortlist(v, j)", "!shortlist(v, po[0])"),
 ('vertex programs are not looked at', "if (!piece(v, po)) break;", ""),
 ('number of the lamps things not compared', "h = add(add(add(add(add(add(n, rec[2])", "h = add(add(add(add(add(add(0, rec[2])"),
]
def tests(w):
    """list of the names of the short tests that fail"""
    m = w.m; E = ents(w); F = []; W0 = lambda n=12, on=2, P=0x1000, **k: (w.fresh(on, P=P), [w.pic(**k) for _ in range(n)])[1]; inc = lambda a, x=1: m.w32(a, m.r32(a) + x)
    L = [[walk(m, h) for h in b.heads] for b in w.b]; J = [[next((x[0] for x in L[q][i] if x[1] == 'jump' and x[3] != w.b[q].heads[i] + 16), 0) for i in range(4)] for q in (0, 1)]; ic = next(i for i in range(4) if J[0][i] and J[1][i])
    def t(name, ok):
        if not ok: F.append(name)
    def moved(name, change, want):
        D = W0(); change(); x = w.pic(); D2 = [w.pic() for _ in range(5)]; t(name, D[-1] == () and x == tuple(want) and D2[-1] == ())
    D = W0(60); t('two real pictures by turns', D[:5] == [(0, 1, 2, 3), (1, 2, 3), (2, 3), (3,), ()] and D[5:] == [()] * 55)
    # chain
    i, j = [(i, j) for i in range(4) for j, (h, l) in enumerate(w.keys(w.b[0], i)[1]) if h >> 20 & 15 == 3][-1]
    def chain(c):
        for b in w.b: ka, K = w.keys(b, i); l = K[j][1] if K[j][1] != 0xe000 else chain.l[b.d]; chain.l[b.d] = l; m.write(b.d + 0x44000 + 4 * 0xe000, m.read(b.d + 0x44000 + 4 * l, 12) + struct.pack('>IIIHHII', 0x2c00, 2, 0x336f0330, 5, c, 0x99, 0)); m.w32(ka + 8 * j + 4, 0xe000)
    chain.l = {}; W0(); chain(6); [w.pic() for _ in range(6)]; chain(7); t('chain of blocks', w.pic() == (i,))
    T5 = [e for e in E if e[0] == 5]; k, a, l = max(T5, key=lambda e: -struct.unpack('>i', m.read(e[1][0], 4))[0]); c = -16 - struct.unpack('>i', m.read(a[0], 4))[0]
    moved('last of %d parts moved' % c, lambda: [m.wf(x + 36 * c + 20, m.rf(x + 36 * c + 20) + 1) for x in a], l); moved('last word of a part', lambda: [inc(x + 36 + 32) for x in a], l)
    B7 = [e for e in E if e[0] == 7]; L7 = B7[0][2]; off = [m.r32(x) for x in B7[0][1]]; row = lambda q, x: w.b[q].pool + 0x379b08 + off[q] // 8 * 9 + (x >> 3) * 144 + 8 + (x & 7) * 16; nb = m.r32(B7[0][1][0] + 12) >> 16; vis = [x for x in range(3 * nb) if any(v << 1 & 0xffffffff for v in m.r32(row(0, x), 3))]
    mv = lambda x, d: [m.wf(row(q, x) + 12, m.rf(row(q, x) + 12) + d) for q in (0, 1)]
    moved('bone moved by 0.02', lambda: mv(vis[7], .02), L7); moved('third number of a turn', lambda: [inc(row(q, vis[9]) + 8) for q in (0, 1)], L7); moved('surface of a figure', lambda: [inc(x + 4, 112) for x in B7[0][1]], L7)
    W0(); base = [m.rf(row(q, vis[7]) + 12) for q in (0, 1)]; D = []
    for k in range(1, 40): [m.wf(row(q, vis[7]) + 12, base[q] + .003 * k) for q in (0, 1)]; D.append(w.pic())
    t('slow movement', sum(L7[0] in x for x in D) >= 15)
    W0(); e = [m.rf(b.eye, 3) for b in w.b]; [m.wf(b.eye, *[x + 1 for x in y]) for b, y in zip(w.b, e)]; t('eye alone', w.pic() == L7)
    W0(); t('picture left out', w.pic(w.P + 2) == (0, 1, 2, 3)); W0(); [m.w32(b.d + 0xf1130, 2) for b in w.b]; [w.pic() for _ in range(3)]; [m.w32(b.d + 0xf1130, 4) for b in w.b]; t('lamps back', w.pic() == (2, 3))
    W0(); b = w.block(w.P + 1); r = b.recs + 48 * 26 + 20; o = m.r32(r); q0 = [m.r32(x.d + 0xf1140 + 464 + 0x44) for x in w.b]; [m.w32(x.d + 0xf1140 + 464 + 0x44, 5) for x in w.b]; m.w32(r, 0); w.pic(full=True); m.w32(r, o); t('no list', w.pic() == (1,))
    cut = lambda q, on: m.w32(J[q][ic], 0x20000000 | (w.b[q].heads[ic] + 16 - 0x30000000) if on else m.r32(J[q][ic]))
    W0(); o = [m.r32(J[q][ic]) for q in (0, 1)]; [inc(b.d + 0xf1140 + 464 * ic + 0x44) for b in w.b]; q = (w.P + 1) & 1; cut(q, 1); w.pic(full=True); t('list cut short', ic in w.pic(other='old')); m.w32(J[q][ic], o[q])
    W0(); [inc(b.d + 0xf1140 + 464 * ic + 0x44) for b in w.b]; q = (w.P + 1) & 1; cut(q, 1); w.pic(full=True); t('list cut short, block in use again', ic in w.pic()); m.w32(J[q][ic], o[q])
    w.fresh(1, P=0x1000 + 128 - 32 * ic - 20); D = [w.pic() for _ in range(19)]; q = (w.P + 1) & 1; cut(q, 1); x = w.pic(full=True); t('list cut short in the picture of the refresh', ic in x and ic in w.pic(other='old')); m.w32(J[q][ic], o[q])
    fp = [[x for x in L[q][1] if x[1] == 0x8e4][0][0] for q in (0, 1)]; w.fresh(2); [m.w32(a + 4, 0x0dfa4001) for a in fp]; D = [w.pic() for _ in range(14)]; t('program made anew', all(1 in x for x in D))
    W0(); [inc(a + 4, 0x80) for a in fp]; D = [w.pic() for _ in range(80)]; t('other commands later', sum(1 in x for x in D) == 1 and any(1 in x for x in D[:66]))
    moved('first word of the lamp record', lambda: [inc(b.d + 0xf1140 + 464 * 2) for b in w.b], (2,)); moved('word 8 of the list of things', lambda: [inc(b.I + 48 * 27 + 32) for b in w.b], (2,)); moved('one thing less', lambda: [inc(b.I + 48 * 28 + 4, -1) for b in w.b], (3,))
    ix = [[x for x in L[q][1] if x[1] == 0x181c][0][0] for q in (0, 1)]; w.fresh(2)
    for q in (0, 1): p = w.b[q].pool; m.w32(p, 0x53434c31, 0); m.w32(p + 12, 0x80000); ty = m.r32(ix[q] + 8); m.w32(ix[q] + 4, p - 0x30000000 + 0x2000); m.w32(ix[q] + 8, ty & ~15 | 1)
    D = [w.pic() for _ in range(12)]; t('half a mark', all(1 in x for x in D))
    P = [b.pool for b in w.b]
    def put(o, off, marks):
        """index list of one draw of lamp 1 in both pictures = place off in the memory of block o; marks = the memories that have the mark"""
        for z in (0, 1): m.w32(P[z], *((0x53434c31, 0x5a7e11b0) if z in marks else (0, 0))); m.w32(P[z] + 12, 0x80000)
        for a in ix: m.w32(a + 4, P[o] - 0x30000000 + off); m.w32(a + 8, m.r32(a + 8) & ~15 | 1)
    for o in (0, 1):
        w.fresh(2); put(o, 0x2000, (o,)); D = [w.pic() for _ in range(24)]; t('short list in memory %d' % o, not any(1 in x for x in D[5:])); put(o, 0x2400, (o,)); D = [w.pic() for _ in range(80)]; t('short list made anew at another place', 1 <= sum(1 in x for x in D) <= 2)
        w.fresh(2); put(o, 0x2000, (1 - o,)); D = [w.pic() for _ in range(12)]; t('index list in memory %d, mark only in the other' % o, all(1 in x for x in D))
    w.fresh(2); w.pic(); D = [w.pic(other='gone', mine=True)]; t('list of this picture read: drawn', D == [(0, 1, 2, 3)])
    ca = [[x for x in L[q][1] if x[1] == 'call' and not w.b[q].pool <= x[3] < w.b[q].pool + 0x402000][0][0] for q in (0, 1)]; h = next(m.r32(b.recs + 48 + 20) for b in w.b[:1]); o = [x[3] for x in walk(m, h) if x[1] == 'call' and not w.b[0].pool <= x[3] < w.b[0].pool + 0x402000 and vp_reads(m, x[3])]; w.fresh(2); [m.w32(a, 2 | (o[0] - 0x30000000)) for a in ca]; D = [w.pic() for _ in range(12)]; t('foreign vertex program', all(1 in x for x in D))
    w.fresh(2); [w.pic() for _ in range(12)]; [m.w32(a, 2 | (o[0] - 0x30000000)) for a in ca]; D = [w.pic(other='gone', mine=True) for _ in range(90)]; t('foreign vertex program comes later', all(1 in x for x in D[66:]))
    return F
def go(name, src):
    d = '@BO3@/build/wf2/attack_lamp/mut/'; open(d + 'keep.c', 'w', newline='\n', encoding='utf8').write(src); partlive.O = d; so = sys.stdout; import io; sys.stdout = io.StringIO()
    try: b, sym = partlive.build('m', [KD.replace('@BO3@/', '') + 'keep.S', 'build/wf2/attack_lamp/mut/keep.c'], {'LK': WK}, AT)
    finally: sys.stdout = so
    world.code = b; assert sym['.lk_link'] == world.sym['.lk_link']; w = World(ARG[0] if ARG else 'r20'); F = tests(w); w.m.close(); return F
F = go('right', SRC); print('the right version: tests that fail:', F, flush=True); bad = len(F)
for name, a, b in M:
    if ARG[1:] and [q for q, _, _ in M].index(name) < int(ARG[1]): continue
    assert SRC.count(a) == 1, (name, SRC.count(a)); F = go(name, SRC.replace(a, b)); bad += not F; print('%-5s %-72s found by: %s' % ('ok' if F else 'WRONG', name, ', '.join(F) or 'NO TEST'), flush=True)
print('ALL FOUND' if not bad else 'NOT ALL FOUND')
