"""dataprof.py name[,name2] thread [min ms]: WHICH DATA the processor waits for. Uses recordings with registers (regtake.py): the load behind a waiting sample is found like in stall.py,
its address is calculated from the registers of the same sample. Result: list of (load place, waiting place, address, function chain) -> grouped by memory area, by object array and by place"""
import sys, os, re, json, collections, math; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, prof, d
NAMES = A[0].split(','); TN = A[1]; LIM = float(A[2]) if len(A) > 2 else .03; PW = 58
LD = re.compile(r'^(lwz|lwzu|lwzx|lbz|lbzx|lbzu|lhz|lhzx|lha|lhax|lwa|lwax|ld|ldx|ldu|lfs|lfsx|lfsu|lfd|lfdx|lvx|lvewx|lvlx|lvrx|lwarx|ldarx)\s+([rfv]\d+|v\d+),(.*)')
line = d.line
def regs(t):
    p = t.split(None, 1)
    if len(p) < 2: return set(), None
    ops = re.findall(r'\b([rfv]\d+)\b', p[1]); w = not (p[0].startswith(('st', 'cmp', 'fcmp', 'dcb', 'mt', 'tw'))); return set(ops[1:] if w else ops), (ops[0] if w and ops else None)
CA = {}
def cause(pc):
    if pc in CA: return CA[pc]
    CA[pc] = r = cause_(pc); return r
def cause_(pc):
    t = line(pc)
    if not t: return None
    src = set(regs(t)[0]); a = pc
    if t.startswith('b') and len(t.split()) > 1 and not src:
        for k in range(1, 6):
            u = line(pc - 4 * k)
            if u and u.startswith(('cmp', 'fcmp')): src = set(regs(u)[0]); a = pc - 4 * k; break
    for k in range(1, 14):
        u = line(a - 4 * k)
        if not u: continue
        m = LD.match(u)
        if m and m[2] in src: return None if '(r1)' in u else a - 4 * k
        r = regs(u)
        if r and r[1] in src and k < 4 and not m: src = (src - {r[1]}) | r[0]
        if u.split()[0] in ('blr', 'b', 'bl', 'bctr'): break
    return None
def address(q, pc, G):
    """address of the load at q from the registers at pc, None if a register was overwritten"""
    m = LD.match(line(q)); o = m[3]; g = re.match(r'(-?\d+)\((r\d+)\)', o)
    if g: need, off = [g[2]], int(g[1])
    else: need, off = [x for x in re.findall(r'r\d+', o)], 0
    if m[3].startswith('0,'): need = need[-1:]
    v = off
    for a in range(q, pc, 4):
        u = line(a); w = regs(u)[1] if u else None
        if w in need: return None
        if u and (u.split()[0] in ('lwzu', 'lbzu', 'lhzu', 'ldu', 'lfsu', 'stwu') ): 
            if re.search(r'\((r\d+)\)', u) and re.search(r'\((r\d+)\)', u)[1] in need: return None
    for x in need: v += int(G[int(x[1:])])
    return v & 0xffffffff
import pickle; CF = prof.D + '_'.join(NAMES) + '_' + TN + '.pkl'
if os.path.exists(CF) and os.path.getmtime(CF) > max(os.path.getmtime(prof.D + n + '.prr') for n in NAMES): S, tot, lost, ms, FM = pickle.load(open(CF, 'rb'))
else:
    S = []; tot = lost = 0; ms = 0; FM = []
    for n in NAMES:
        J = json.load(open(prof.D + n + '.rrj')); nt = len(J['threads']); th = J['threads'].index(TN); rec = 4 + PW * nt; X = np.fromfile(prof.D + n + '.prr', '>u4'); X = X[:len(X) // rec * rec].reshape(-1, rec).astype(np.int64); k = J['frame_ms'] / len(X) / len(NAMES); FM.append(J['frame_ms'])
        Q = X[:, 4 + PW * th:4 + PW * th + PW]; Q = Q[Q[:, 0] >> 31 == 0]; ms += len(Q) * k
        for r in Q:
            pc = int(r[0])
            if not 0x10000 <= pc < 0xdd0000: continue
            q = cause(pc)
            if not q: continue
            tot += k; ea = address(q, pc, r[26:58])
            if ea is None: lost += k
            S.append((q, pc, ea, k, r[1], tuple(int(y) for y in r[2:10])))
    pickle.dump((S, tot, lost, ms, FM), open(CF, 'wb'))
def area(a):
    if a is None: return 'unbekannt'
    if a < 0xdd0000: return 'Programm/Konstanten'
    if a < 0xe46400: return 'Daten'
    if a < 0x2ca0000: return 'bss'
    if a < 0x30000000: return 'andere'
    if a < 0x40000000: return 'Halde'
    if a >= 0xd0000000 and a < 0xe0000000: return 'Stapel'
    return 'sonst %x' % (a >> 28)
if __name__ == '__main__':
    print('%s %s: Bild %s ms, wach %.2f ms, davon Warten auf Daten %.2f ms, Adresse unbekannt %.2f ms' % (A[0], TN, FM, ms, tot, lost))
    C = collections.Counter()
    for s in S: C[area(s[2])] += s[3]
    print({a: round(b, 2) for a, b in C.most_common()})
    P = collections.defaultdict(lambda: [0, collections.Counter(), collections.Counter()])
    for q, pc, ea, k, lr, ch in S:
        if ea is None: continue
        p = P[ea >> 16]; p[0] += k; p[1][q] += k; p[2][ea >> 7] += 1
    print('Seiten zu 64 KB:'); 
    for g, p in sorted(P.items(), key=lambda x: -x[1][0])[:45]: print('  %x0000 %.3f ms  %d Zeilen gesehen, wichtigste Zeile %x (%d)  Stellen: %s' % (g, p[0], len(p[2]), p[2].most_common(1)[0][0] << 7, p[2].most_common(1)[0][1], '  '.join('%x %.3f' % (q, m) for q, m in p[1].most_common(5))))
    L = collections.defaultdict(list)
    for q, pc, ea, k, lr, ch in S: L[q].append((ea, k))
    print('Stellen:')
    for q, l in sorted(L.items(), key=lambda x: -sum(y[1] for y in x[1]))[:60]:
        t = sum(y[1] for y in l)
        if t < LIM: break
        e = [y[0] for y in l if y[0] is not None]; g = 0
        for y in set(e): g = math.gcd(g, y - min(e))
        print('  %.3f ms %x in %x: %s | %d Adressen, %d Zeilen, Raster %x, %s..%s' % (t, q, prof.fstart(q), line(q), len(set(e)), len(set(y >> 7 for y in e)), g, '%x' % min(e) if e else '-', '%x' % max(e) if e else '-'))
