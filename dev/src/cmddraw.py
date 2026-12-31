"""Every draw call of one step with its vertex arrays, index place, programs: cmddraw.py name step [n]  (n = print the first n in full)"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmdscan import *
TY = {1: 's16n', 2: 'f32', 3: 'f16', 4: 'u8n', 5: 's16', 6: 'cmp', 7: 'u8'}; SZ = {1: 2, 2: 4, 3: 2, 4: 1, 5: 2, 6: 4, 7: 1}
AT = 'pos wgt nrm col0 col1 fog psz bidx t0 t1 t2 t3 t4 t5 t6 t7'.split()
def draws(m, step):
    H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; start = max(R, key=lambda r: r[1])[0]
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; G = {}; cur = None; ext = []; vpw = 0
    for a, me, V in walk(m, start):
        if isinstance(me, str): return
        if me == 0x20000: ext.append(V[0]); continue
        if me == 0x20001: continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: return
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x == 0x1808:
                if v: cur = {'prim': v, 'n': 0, 'parts': 0, 'kind': None, 'a': a}
                elif cur:
                    if st and st[-1] == step: cur.update(G=dict(G), ext=ext); yield cur
                    ext = []; G['const'] = 0; cur = None
            elif x in (0x1824, 0x1814) and cur: cur['n'] += (v >> 24) + 1; cur['parts'] += 1; cur['kind'] = 'idx' if x == 0x1824 else 'arr'; cur.setdefault('first', v & 0xffffff)
            elif 0x1f00 <= x < 0x2000: G['const'] = G.get('const', 0) + 1
            else: G[x] = v
if __name__ == '__main__':
    m = Mem(sys.argv[1]); step = int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 6; L = list(draws(m, step)); print(NAMES[step], len(L), 'Zeichenaufrufe')
    F = collections.Counter(); I = collections.Counter(); S = collections.Counter(); P = collections.Counter()
    for d in L:
        g = d['G']; k = []
        for j in range(16):
            f = g.get(0x1740 + 4 * j, 0)
            if f >> 4 & 15: o = g.get(0x1680 + 4 * j, 0); k.append('%s:%s*%d/%d%s' % (AT[j], TY.get(f & 15, '?'), f >> 4 & 15, f >> 8 & 255, 'H' if o >> 31 else 'V'))
        d['fmt'] = ' '.join(k); F[d['fmt']] += d['n']; I['Hauptspeicher' if g.get(0x1820, 0) & 1 else 'VRAM', '32 Bit' if not g.get(0x1820, 0) & 16 else '16 Bit'] += d['n']; P[g.get(0x8e4)] += 1; S[g.get(0x1ff4)] += d['n']
    print('Vertexformate (Indizes):'); [print('  %7d  %s' % (n, k)) for k, n in F.most_common(12)]
    print('Indizes liegen in:', dict(I)); print('verschiedene Pixelprogramme', len(P)); print('Attributmasken', {hex(k or 0): n for k, n in S.items()})
    for d in L[:N]:
        g = d['G']; print('%x prim %d %s n=%d parts=%d konst=%d vpstart=%s fp=%x fremde Listen %s' % (d['a'], d['prim'], d['kind'], d['n'], d['parts'], g.get('const', 0), g.get(0x1ea0), g.get(0x8e4, 0), ['%x' % x for x in d['ext']]))
        print('    ', d['fmt'])
