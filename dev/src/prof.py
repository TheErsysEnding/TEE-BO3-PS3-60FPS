"""Evaluates the sampling of the plugin (command "prof", taken with proftake.py): prof.py name thread [what]
name = logs/zm6/name.prf, thread = main server draw helper async sound; shares are given as ms per picture
what: self (default) functions by own time | incl functions with everything below | hot instructions | tree fn [min] calls below a function | wait where it waits | fn addr hot spots of one function"""
import sys, collections, bisect; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import numpy as np
from elfppc import Elf
D = '@BO3@/logs/zm6/'; E = Elf('@BO3@/input/EBOOT.elf'); W0, B0 = E.W, E.B
import json, os, re
def load(name, nt, pw=14):
    """samples; places inside a dense layout (src/layout) are given as the old addresses, RAW=1 keeps them"""
    a = np.frombuffer(open(D + name + '.prf', 'rb').read(), '>u4'); r = 4 + pw * nt; a = a[:len(a) // r * r].reshape(-1, r)
    try: m = '@BO3@/build/%s.map.json' % json.load(open(D + name + '.prj')).get('build', '')
    except Exception: return a
    if os.environ.get('RAW') or not os.path.exists(m): return a
    J = json.load(open(m)); lo, hi = [int(x, 16) for x in J['room']]; M = np.array(sorted([int(x, 16) for x in q] for q in J['map']), dtype=np.int64); a = a.astype(np.int64)
    def old(v, d):
        """d = 4 for return addresses: the call in front of them decides"""
        x = (v & 0x7fffffff) - d; k = (x >= lo) & (x < hi); i = np.clip(np.searchsorted(M[:, 0], x[k], 'right') - 1, 0, len(M) - 1); y = M[i, 2] + np.minimum(x[k], M[i, 1] - 4) - M[i, 0]; o = v.copy(); o[k] = y + d | v[k] & 0x80000000; return o
    for t in range(nt): c = 4 + pw * t; a[:, c] = old(a[:, c], 0); a[:, c + 1:c + pw] = old(a[:, c + 1:c + pw], 4)
    return a.astype('>u4')
def caves():
    """names of my own code behind the program (patch and timers)"""
    try: v = int((re.findall(r'bo3zm(\d+)', os.environ.get('BUILD', '')) or ['12'])[0]); v = 19 if 'bo3zmt' in os.environ.get('BUILD', '') else v; j = json.load(open('@BO3@/build/patch/zm_all%d.patch.json' % (10 if v >= 19 else 2))); return sorted((v, k) for k, v in j['sym'].items() if j['cave'] <= v < j['cave'] + j['len']), j['cave'] + j['len']
    except Exception: return [], 0
CV, CEND = caves(); CA = [a for a, n in CV]
def newparts():
    """version 20 and later: names of the parts between the end of the game's program and dc3600 (build/patch/zm_tNN[s].parts.json)"""
    m = re.match(r'bo3zmt(\w+)', os.environ.get('BUILD', '')); p = m and '@BO3@/build/patch/zm_t%s.parts.json' % m[1]
    if not p or not os.path.exists(p): return []
    r = []; J = json.load(open(p)); EN = set()
    for c in [J.get('config')] if J.get('config') else []:
        for v in json.load(open(c))['parts'].values(): EN |= {str(x[2]).split()[-1] for x in v.get('places', []) if len(x) > 2}
    for k, q in J['parts'].items():
        if 'at' not in q: continue
        at = int(q['at'], 16) if isinstance(q['at'], str) else q['at']; y = {(int(v, 16) if isinstance(v, str) else v): n for n, v in (q.get('sym') or {}).items()}
        r.append((at, k)); dot = any(n.startswith('.') for n in y.values()); r += [(v, k + ':' + n.lstrip('.')) for v, n in y.items() if at <= v < at + q['size'] and (n.startswith('.') and not n.startswith('.L') if dot else n in EN)]; r.append((at + q['size'], ''))
    d = {}
    for v, n in sorted(r): d[v] = n if n or v not in d else d[v]
    return sorted(d.items())
NV = newparts(); NA = [a for a, n in NV]
def stubs(build='bo3zm12'):
    """the timing stubs of a measuring build replace the return address: exit stub number -> address behind the original call"""
    import struct; b = '@BO3@/build/' + build; j = json.load(open(b + '.json')); f = open(b + '.elf', 'rb').read(); y = j['sym']
    o = y['table'] - 0x10000 + struct.unpack_from('>Q', f, struct.unpack_from('>Q', f, 32)[0] + 8)[0]
    return y['exits'], [struct.unpack_from('>I', f, o + 16 * i)[0] + 4 for i in range(j['sites'])]
XB, XT = stubs(os.environ.get('BUILD', 'bo3zm12'))
def back(a): return XT[(a - XB) // 16] if XB <= a < XB + 16 * len(XT) else a
def fstart(a):
    if a < B0 or a >= 0x10000000: return a & ~0xffff
    if a >= 0xdc3700:
        if a < CEND: return CV[bisect.bisect_right(CA, a) - 1][0]
        return 0xdcffff
    if NA and NA[0] <= a < 0xdc3600: return NA[bisect.bisect_right(NA, a) - 1]
    i = bisect.bisect_right(E.starts, a) - 1; return E.starts[i] if i >= 0 else a
N = {0x5b5160: 'Com_Frame', 0x1e4de4: 'SCR_UpdateScreen', 0x16dee0: 'Szene', 0xe48d0: 'Figuren/Objekte', 0x41d668: 'Zeichenlisten', 0xdcffff: 'Zeitmessung (Trampolin)', 0x1197c8: 'Vorhersage', 0x328340: 'G_RunFrame', 0x5ed9bc: 'SendClientMessages', 0x1c20d4: 'Skripte', 0x292778: 'Zombie-Zustand', 0x61e640: 'Jobwarten', 0x192ec: 'Jobwarten innen'}
N.update({a: 'eigen:' + n for a, n in CV})
N.update({a: 'neu:' + n for a, n in NV if n})
nm = lambda f: '%x %s' % (f, N.get(f, 'PRX' if f >= 0x1000000 else ''))
def chain(row):
    """functions of one sample, innermost first; the return address register is only used when the frame chain does not already contain it"""
    pc, lr, *st = [int(x) for x in row]; lr = back(lr); st = [back(x) for x in st if x]; c = [fstart(pc)]
    if lr and fstart(lr - 4) != c[0] and (not st or fstart(st[0] - 4) != fstart(lr - 4)) and B0 <= lr < 0xe00000: c.append(fstart(lr - 4))
    for x in st: c.append(fstart(x - 4))
    return c
if __name__ == '__main__':
    name, tn = sys.argv[1:3]; what = sys.argv[3] if len(sys.argv) > 3 else 'self'; X = sys.argv[4:]; J = json.load(open(D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(tn); ms = J['frame_ms']
    pw = J.get('words', 14); R = load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); n = len(T); k = ms / n; wt = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; pcs = T[:, 0]; d = np.diff(R[:, 0].astype(np.int64)) & 0xffffffff
    print('%s: %d Stichproben, Abstand %.0f us, zu spaet %d, Bild %.2f ms, schlaeft %.1f %% = %.2f ms, rechnet oder wartet auf den Prozessor %.2f ms' % (tn, n, d.mean() / 79.8, (R[:, 1] >> 31).sum(), ms, 100 * wt.mean(), wt.sum() * k, (~wt).sum() * k))
    if what == 'self':
        C = collections.Counter(fstart(int(p)) for p in pcs[~wt])
        for f, c in C.most_common(int(X[0]) if X else 60): print('%6.2f ms %5.1f %%  %s' % (c * k, 100 * c / n, nm(f)))
    elif what == 'incl':
        C = collections.Counter(); S = collections.Counter()
        for row, w in zip(T, wt):
            c = chain(row); S[c[0]] += 1
            for f in set(c): C[f] += 1
        for f, c in C.most_common(int(X[0]) if X else 80): print('%6.2f ms, selbst %5.2f  %s' % (c * k, S[f] * k, nm(f)))
    elif what == 'hot':
        import d as dis
        C = collections.Counter(int(p) for p in pcs[~wt])
        for p, c in C.most_common(int(X[0]) if X else 60): print('%6.3f ms  %x in %s:  %s  | davor %s' % (c * k, p, nm(fstart(p)), dis.line(p), ' ; '.join(dis.line(p - 4 * i) for i in (3, 2, 1))))
    elif what == 'wait':
        C = collections.Counter()
        for row in T[wt]: C[' < '.join('%x' % f for f in chain(row)[:7])] += 1
        for f, c in C.most_common(30): print('%6.2f ms  %s' % (c * k, f))
    elif what == 'tree':
        root = int(X[0], 16); mn = float(X[1]) if len(X) > 1 else .15; TR = {}; hit = 0
        for row in T:
            c = chain(row)[::-1]
            if root not in c: continue
            hit += 1; t = TR
            for f in c[c.index(root):]: t = t.setdefault(f, {}); t['n'] = t.get('n', 0) + 1
        def show(t, lv):
            for f, u in sorted(((f, u) for f, u in t.items() if f != 'n'), key=lambda x: -x[1]['n']):
                if u['n'] * k < mn: continue
                own = u['n'] - sum(v['n'] for g, v in u.items() if g != 'n'); print('%s%6.2f ms  selbst %5.2f  %s' % ('  ' * lv, u['n'] * k, own * k, nm(f))); show(u, lv + 1)
        show(TR, 0)
    elif what == 'fn':
        import d as dis
        f = int(X[0], 16); e = E.fend(f); C = collections.Counter(int(p) for p in pcs[~wt] if f <= p < e); tot = sum(C.values()); print('%s bis %x: %.2f ms' % (nm(f), e, tot * k)); mn = float(X[1]) if len(X) > 1 else .01
        last = 0
        for p in sorted(C):
            if C[p] * k >= mn:
                for q in range(max(last + 4, p - 16), p + 4, 4): print('%s %x %s' % ('%6.3f' % (C[q] * k) if C[q] else '      ', q, dis.line(q)))
                print('      --') if p != last + 4 else None; last = p
