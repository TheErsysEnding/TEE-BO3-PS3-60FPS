"""t_dbt.py fire|r20: the TEST piece (pc/dbt, depth bounds) in the real job: switches 0 (as the finished piece), 10, 20, 40 hex: commands, constants, records"""
import sys, importlib.util; SN = sys.argv[1] if len(sys.argv) > 1 else 'fire'; sys.argv = ['t_marks.py', SN]
s = open('@BO3@/build/wf2/fx/lit/t_marks.py', encoding='utf8').read(); exec(s[:s.index('K.sort(key=')])
sp = importlib.util.spec_from_file_location('mk2', H + 'pc/dbt/mkpiece.py'); mk2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk2)
K.sort(key=lambda k: k & 0xffff); j = next(i for i, k in enumerate(old) if k in cl); keys = K[:j] + cl + K[j:]; base = open(IMG, 'rb').read()
Ra = mkpiece.build(); ia, pa = mkpiece.image(Ra, EA, WORK); open(H + 'pc.img', 'wb').write(pa); assert not build('jn', ia, [H + 'pc.img@34000'])
Rb = mk2.build(); ib, pb = mk2.image(Rb, EA, WORK); open(H + 'pd.img', 'wb').write(pb); assert not build('jd', ib, [H + 'pd.img@34000'])
posb = m.u(0x1967880 + 108) + 16; pt = [(FE + 0x40000 + 16 * i, d) for i, d in T.items()] + EXTRA + list(P.items()); LIM = 0x3c214700; W_ = lambda pc, sw: pt + [(EA, pc), (WORK, P32(sw, posb, (0x32b7e000 - 0x30000000) | 0x80000000, LIM))]
a, = multi('jn', ia, [dict(fd=FE, put=W_(pa, 0), keys=keys)], m, puts=True); L = multi('jd', ib, [dict(fd=FE, put=W_(pb, w), keys=keys) for w in (0, 0x10, 0x20, 0x40)], m, puts=True)
C0 = constants(a); print('finished piece: draws', len(C0), 'SPE %.4f ms' % (a.cyc / 3.192e6)); DB = (0x380, 0x384, 0x388); nb = lambda R: {k: v for k, v in R.items() if k not in DB}; soft = lambda c: struct.unpack('>4I', c[0])[3] in (0x3f800000, 0x40000000)
for w, x in zip((0, 0x10, 0x20, 0x40), L):
    D = constants(x); rec = sum(1 for _, d in x.puts if len(d) == 16 and d[0] == 0xca); q = 0; bad = 0; n2 = 0
    for ix, bs, c, tp, R in C0:
        cloudd = 0 not in c or 'x' if False else len(ix) not in range(6, 6000) or len(c.get(0, b'')) != 16
        if w == 0x40 and not (R.get(0x1680) == ((0x32b7e000 - 0x30000000) | 0x80000000)) and 0 in c and soft(c) and D[q][4].get(0x380) == 1:
            u, v = D[q], D[q + 1]; q += 2; n2 += 1
            ok = u[:4] == (ix, bs, c, tp) and nb(u[4]) == nb(R) and [u[4][k] for k in DB] == [1, LIM + 0x80, 0x3f800000] and v[0] == ix and v[1] == bs and v[3] == tp and {k: z for k, z in v[2].items() if k} == {k: z for k, z in c.items() if k} and v[2][0] == c[0][:12] + b'\xbf\x80\0\0' and [v[4][k] for k in DB] == [1, 0, LIM]
            r1 = {k: z for k, z in nb(v[4]).items() if nb(R).get(k) != z}; ok = ok and not r1; bad += not ok
            if not ok and bad < 3: print('  WRONG', q, u[0] == ix, u[2] == c, [hex(u[4].get(k, 0)) for k in DB], [hex(v[4].get(k, 0)) for k in DB], v[2][0].hex(), r1)
        else:
            u = D[q]; q += 1; ok = u[:4] == (ix, bs, c, tp) and nb(u[4]) == nb(R); e = [u[4].get(k) for k in DB]; ok = ok and (e in ([None] * 3, [0, 0, 0x3f800000]) if w in (0, 0x40) or e[0] != 1 else e == ([1, 0x3f7ff900, 0x3f7ff900] if w == 0x10 else [1, 0, 0x3f800000])); bad += not ok
            if not ok and bad < 3: print('  WRONG single', q, u[0] == ix, u[2] == c, e, {hex(k): (hex(z), hex(nb(R).get(k, -1) & 0xffffffff)) for k, z in nb(u[4]).items() if nb(R).get(k) != z})
    print('switch %2x: draws %d (all used %s), divided %d, with the test on %d, wrong %d, records %d, SPE %.4f ms; state behind the last draw: %s' % (w, len(D), q == len(D), n2, sum(d[4].get(0x380) == 1 for d in D), bad, rec, x.cyc / 3.192e6, [hex(z) for z in [v for O in [follow2(x)] for _, y, V in O if type(y) is int and y & 0xfffc == 0x380 for v in V][-1:]]))
