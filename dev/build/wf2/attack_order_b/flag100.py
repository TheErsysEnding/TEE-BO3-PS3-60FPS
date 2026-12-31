"""flag100.py exe,... : a figure surface whose corners lie at an address of their own (flag 100, +32 = address): what do the programs make of it? The buffer address of the surface points to other data then (here: 64 KB further)"""
import sys; EX = sys.argv[1].split(','); sys.argv = ['x', 'org', '1', '1']; exec(open('@BO3@/build/wf2/attack_order_b/rnd.py', encoding='utf8').read().split("if __name__ == '__main__':")[0])
r = np.random.default_rng(4); c = case(r, 5000, 0)
for exe in EX:
    for fl in (0, 0x100):
        s = msim.Script(); w.base(s, open(ME + '/sim/%s.bin' % exe, 'rb').read())
        def ex(q):
            put(q, c)
            if fl:      # the real corners stay where they are and +32 holds their address (what the drawing job reads), the buffer of the surface holds something else
                q.M(x0.adr + 20, P32(x0.fl | fl)); q.M(x0.adr + 32, P32(PA)); b = b0.copy(); b[13] = 0x80000000 | (PA - 0x30000000 + 0x100000 - (PA & 0x3fffffff) % 16) & 0x0fffff00; b[13] = (0x80000000 + 0x100 - (PA & 0xff)) & 0xffffffff; q.M(int(q0[12]), b.astype('>u4').tobytes())
        w.one(s, c[0], c[1], 0x10000, extra=ex); O, txt, rc = msim.run('', w.regs, s, 'f100', exe='/tmp/aob_' + exe)
        if rc: print(exe, 'flag %x' % fl, 'THE JOB STOPS:', txt.strip().split('\n')[0][:120]); continue
        tab = np.frombuffer(O[2][2], '>u4'); mem = np.frombuffer(O[3][2], '>u4'); v = int(tab[x0.slot]); I = c[8]
        if v == 0x20000: print(exe, 'flag %x' % fl, 'table: nothing left of the surface'); continue
        b_ = w.pool + w.used; d = mem[(0x30000000 + (v & 0x1ffffffc) - b_) // 4:]; n = int(d[7]) >> 18 & 0x7ff; t = sum((int(q) >> 24) + 1 for q in d[8:8 + n]); full = not d[4] & 1 or 0x30000000 + int(d[3]) == IA
        if full: print(exe, 'flag %x' % fl, 'the list of the game, %d indices (%d expected)' % (t, 3 * NT)); continue
        g = removed(I, np.frombuffer(O[3][2], '>u2', t, 0x30000000 + int(d[3]) - b_).reshape(-1, 3).astype(np.int64)); J = judge(c, g, 'n'); print(exe, 'flag %x' % fl, 'own list, left out', int(g.sum()), 'of', NT, '| wrong (chip paints them):', len(J[False, 'n'][0]))
