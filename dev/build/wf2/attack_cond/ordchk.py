"""ordchk.py: the part 'order' in the real job (emulator): the same draws, only two blocks changed places; every draw has the same registers; constants that differ are left over from other kinds of surfaces: which vertex programs draw them and do they read these constants?"""
import sys, collections; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import chk
from chk import *
def vprog(ver, s, view, t, fb):
    """vertex program memory after the list has been followed (programs that the list itself loads), and the start slot per draw"""
    V_.w = lambda a: fb if a == 0xe0be58 else W0(a); m = c.Mem(D + '%s_%s_%s_%d.bin' % (ver, s, view, t)); start = V_.w(fb + 0xda2d0 + 128 + 48 * t + 8); Q, _ = c.records(m, t); vp = {}; at = 0; n = 0; T = 0; R = []; st = 0
    for a, me, V in c.walk(m, start, Q):
        if isinstance(me, str): break
        if me >= 0x20000: continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1efc: continue
        for i, v in enumerate(V):
            q = me + (0 if ni else 4 * i)
            if q == 0x1e9c: at = v * 4
            elif 0xb80 <= q < 0xc00: vp[at] = v; at += 1
            elif q == 0x1ea0: st = v
            elif q == 0x1824: T += 1
            elif q == 0x1808:
                if v: T = 0
                elif T:
                    con = set(); k = st; ln = 0
                    while 4 * k + 3 in vp:
                        w = [vp[4 * k + j] for j in range(4)]; src = [(w[1] & 0xff) << 9 | w[2] >> 23, w[2] >> 6 & 0x1ffff, (w[2] & 0x3f) << 11 | w[3] >> 21]; ln += 1
                        if any(x & 3 == 3 for x in src): con.add((w[1] >> 12 & 0x1ff, bool(w[3] >> 1 & 1)))
                        k += 1
                        if w[3] & 1: break
                    R.append((st, ln, frozenset(con))); T = 0
    return R
for s, view, fb in (('r20', '1b7e510', 0x1a8ac80), ('fire', '1b7ef40', 0x1997400)):
    snap(s)
    for o, q in (('Dold', 'Do'), ('Dm', 'Dmo')):
        a, ea, _, _, _ = walk(o, s, view, 29, fb); b, eb, _, _, _ = walk(q, s, view, 29, fb); ra, xa = group(a, ea); rb, xb = group(b, eb); pa = vprog(o, s, view, 29, fb); pb = vprog(q, s, view, 29, fb); assert len(pa) == len(a) and len(pb) == len(b)
        W = collections.defaultdict(list)
        for i, d in enumerate(a): W[d['ind'], d['prim'], d['st'].get(0x1680), d['st'].get(0x8e4)].append(i)
        perm = [W[d['ind'], d['prim'], d['st'].get(0x1680), d['st'].get(0x8e4)].pop(0) if W[d['ind'], d['prim'], d['st'].get(0x1680), d['st'].get(0x8e4)] else None for d in b]; assert None not in perm and not any(W.values())
        runs = []
        for x in perm:
            if runs and runs[-1][1] == x - 1: runs[-1][1] = x
            else: runs.append([x, x])
        dr = collections.Counter(); dc = collections.Counter(); read = 0; cnt = 0
        for j, i in enumerate(perm):
            p, r = a[i], b[j]
            for k in set(p['st']) | set(r['st']):
                if p['st'].get(k) != r['st'].get(k) and not (k == 0xa6c and p['st'].get(k, 0x204) == r['st'].get(k, 0x204)): dr[hex(k) if k >= 0 else k] += 1
            h = {k // 4 for k in set(p['C']) | set(r['C']) if p['C'].get(k) != r['C'].get(k)}
            for k in h: dc[k] += 1
            assert pa[i][1:] == pb[j][1:]
            if any(x[0] in h or x[1] for x in pb[j][2]) and h: read += 1
            cnt += ra.get(i) != rb.get(j)
        print(s, o, '->', q, 'draws', len(b), 'blocks in the new order (old numbers):', runs[:8], len(runs), '; other registers:', dict(dr), '; other constants (constant: draws):', dict(dc), '; draws that read such a constant (or read with an index):', read, '; programs without code in the list:', sum(1 for x in pb if x[1] == 0), '; other counter number:', cnt, '; mistakes', xa, xb)
