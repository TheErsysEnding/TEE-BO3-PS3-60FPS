"""tab1.py SNAP...: walks all effect elements like trimtab.c does and counts what its rules do not look at"""
import sys, collections; A = sys.argv[1:] or ['fire']; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
PT = 0x14f2780; KNOWN = set('84eaf22a df736c10 ba2b94b3 ee56714d f8527630 b40d2c2a 4ca6cd11 bbc1ecdb'.split())
for sn in A:
    S = Snap(sn); u = S.u32; ok = lambda a: 0x10000 <= a < 0x40000000 and S.ok(a, 4)
    def pool(t, size):
        p, sz, n, a, b, q = [u(PT + 24 * t + 4 * k) for k in range(6)]; assert sz == size, (t, sz); fr = set()
        while p <= q < p + sz * n and q not in fr: fr.add(q); q = u(q)
        return p, n, fr
    mp, mn, mf = pool(6, 0x28); ep, en, ef = pool(39, 0x50); C = collections.Counter(); MI = {}; why = collections.Counter(); ex = {}
    def mat(m):
        if m in MI: return MI[m]
        w = [u(m + 4 * i) for i in range(10)]; tab, ts, t, end, st = w[4], w[6], w[7], w[8], w[9]; r = dict(ok=0, why='', names=set(), passes=set(), blends=set(), tex=[]); MI[m] = r
        if not all(map(ok, (tab, ts, t, end, st))): r['why'] = 'pointer'; return r
        bad = ''
        for k in range(37):
            b = S.u8(tab + k)
            if b == 255: continue
            q = u(ts + 12 + 4 * k)
            if not ok(q): continue
            s0, s1 = u(st + 8 * b), u(st + 8 * b + 4); r['blends'].add((k, '%x' % (s0 & 0x7ff), '%x' % (s0 >> 16 & 0x7ff), s0 >> 11 & 3, s1 & 1, '%08x %08x' % (s0, s1)))
            if (s0 & 0x7ff) not in (0x165, 0x125) or (s0 >> 16 & 0x7ff) != (s0 & 0x7ff) or (s0 & 0x1800) != 0x800 or s1 & 1: bad = bad or 'blend'
            n = u(q + 4) & 0xffff; r['passes'].add(n)
            for i in range(n):
                p = u(q + 16 + 40 * i); nm = S.cs(u(p), 40) if ok(p) and ok(u(p)) else '?'; r['names'].add(nm)
                if not nm.startswith('effect_simple.hlsl#'): bad = bad or 'program ' + nm.split('#')[0]
        while t < end:
            h, im = u(t), u(t + 12); r['tex'].append((h, im) + tuple(u(t + 4 * j) for j in (1, 2, 4, 5))); t += 24
        c = [x[1] for x in r['tex'] if x[0] == 0xa0ab1041]
        if len(c) != 1: bad = bad or '%d colour pictures' % len(c)
        elif not S.ok(c[0], 56): bad = bad or 'picture pointer'
        else:
            i = c[0]; f, s = u(i + 8), u(i + 16); w_, h_ = s >> 16, s & 0xffff; r['im'] = i; r['f'] = f; r['wh'] = (w_, h_)
            if (f & 255) != 0x29 or (f >> 8 & 255) not in (0x86, 0x88) or w_ < 8 or h_ < 8 or w_ & (w_ - 1) or h_ & (h_ - 1): bad = bad or 'format %08x %dx%d' % (f, w_, h_)
        r['why'] = bad; r['ok'] = not bad; return r
    n0 = 0
    for i in range(en):
        x = ep + 0x50 * i
        if x in ef: continue
        a = u(x + 0x1c); n = (u(x + 8) >> 16) + (u(x + 8) & 0xffff) + (u(x + 12) >> 16) + (u(x + 12) & 0xffff)
        if not ok(a) or n > 1024: C['effect skipped'] += 1; continue
        for j in range(n):
            e = a + 0x21c * j; kind = S.u8(e + 0xc8); v = S.u8(e + 0xc9); z = any(bytes(S.rd(e + 0xe4, 0x3c))); C['kind %d' % kind, 'bytes e4..11f not 0' if z else 'bytes 0'] += 1
            if kind > 4: continue
            n0 += 1; b = S.rd(e + 0xbc, 16); fl, lc, lr = b[0], b[4], b[5]; o = u(e + 0xe0)
            ms = [o] if v == 1 else [u(o + 0x40 * k) for k in range(v)] if ok(o) and S.ok(o, 0x40 * v) else []
            if not ms: C['no visuals'] += 1; continue
            R = [mat(m) if mp <= m < mp + 0x28 * mn else dict(ok=0, why='not a material') for m in ms]
            if not all(r['ok'] for r in R): why[next(r['why'] for r in R if not r['ok'])] += 1; continue
            C['takes part'] += 1
            if not fl & 0x80 and (lc or lr): C['flag 80 OFF but a grid'] += 1; ex.setdefault('off', []).append('%x' % e)
            if v > 1: C['several pictures'] += 1
            if len({(r['wh']) for r in R}) > 1: C['pictures of different size'] += 1
            for r in R:
                im = r['im']; d = u(im + 24) << 32 | u(im + 28); cl = d >> 17 & 3; rm = u(im + 12)
                C['class %d' % cl] += 1; C['remap %08x' % rm] += 1; C['f %08x' % (r['f'] & 0xffff)] += 1; C['mips %d of %dx%d' % ((r['f'] >> 16 & 0xff,) + r['wh'])] += 0
                for nm in r['names']:
                    h = nm.split('#')[1][:8]; C['program ' + ('known ' if h in KNOWN else 'UNKNOWN ') + h] += 1
                for p in r['passes']: C['passes %d' % p] += 1
                hs = tuple('%08x' % t[0] for t in r['tex']); C['textures ' + ' '.join(hs)] += 1
                for k, b1, b2, at, zw, raw in r['blends']: C['state ' + raw] += 1
    print('==', sn, n0, 'sprite elements')
    for k, c in sorted(C.items(), key=lambda q: str(q[0])): print('  %6d  %s' % (c, k))
    print('  not taken:', why.most_common(12)); print('  examples', {k: q[:6] for k, q in ex.items()})
