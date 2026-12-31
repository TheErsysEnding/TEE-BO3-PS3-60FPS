"""All drawing commands of one picture: cmdscan.py take name addr len [addr len ...] | cmdscan.py show name [step]
take stops the drawing thread after a picture and copies the memory ranges with the command lists; show follows the stream from the
start of the last picture and counts per drawing step: draw calls, triangles, vertices, length of the vertex programs, constants"""
import sys, json, struct, time, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
L = '@BO3@/logs/zm6/'; NAMES = [n for a, n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]
def take(name, R):
    from remote import send; from ps3 import ftp, get, T
    f = ftp(); print(send(f, 'gpu 1; wait 400; snap ' + ' '.join(R), 60).strip()); time.sleep(1); d = get(f, T + 'tee_dump.bin'); f.quit(); open(L + name + '.cmd', 'wb').write(d); print(len(d), 'Byte')
class Mem:
    def __init__(s, name):
        d = open(L + name + '.cmd', 'rb').read(); s.h = struct.unpack_from('>16I', d); o = 64; s.R = []
        while o + 8 <= len(d): a, n = struct.unpack_from('>2I', d, o); s.R.append((a, n, d[o + 8:o + 8 + n])); o += 8 + n
        s.base = s.h[4]
    def u(s, a):
        for b, n, x in s.R:
            if b <= a and a + 4 <= b + len(x): return struct.unpack_from('>I', x, a - b)[0]
        return None
def walk(m, start, end=None, maxn=3000000):
    """yields (address, method, [values]) in the order the chip reads them"""
    a = start; ret = []; n = 0
    while n < maxn:
        n += 1; w = m.u(a)
        if w is None: yield a, 'FEHLT', []; return
        if end and a == end: return
        if w & 0xe0000003 == 0x20000000:
            t = m.base + (w & 0x1ffffffc)
            if t == a: yield a, 'WARTET', []; return
            a = t; continue
        if w & 3 == 1: a = m.base + (w & 0xfffffffc); continue
        if w & 3 == 2:
            t = m.base + (w & 0x1ffffffc)
            if m.u(t) is None: yield a, 0x20000, [t]; a += 4; continue      # list outside the copied memory (vertex programs of the materials)
            yield a, 0x20001, [t]; ret.append(a + 4); a = t; continue
        if w == 0x20000:
            if not ret: yield a, 'RETURN?', []; return
            a = ret.pop(); continue
        c = w >> 18 & 0x7ff; me = w & 0xfffc
        if not c: a += 4; continue
        V = [m.u(a + 4 + 4 * i) or 0 for i in range(c)]; yield a, me | (0x10000 if w & 0x40000000 else 0), V; a += 4 + 4 * c
TRI = {5: lambda n: n // 3, 6: lambda n: max(n - 2, 0), 7: lambda n: max(n - 2, 0), 8: lambda n: n // 2, 9: lambda n: max(n - 2, 0), 10: lambda n: max(n - 2, 0)}
def frame_start(m):
    """address of the last complete picture's first mark: step 1 (3D) begin, searched backwards from the current write position"""
    base, slot = m.h[14], m.h[15]; ng = len(NAMES); want = 0x01000000 | (base + slot * 2 * ng + 2) << 4; H = []
    for b, n, x in m.R:
        k = x.find(struct.pack('>II', 0x00041800, want))
        while k >= 0: H.append(b + k); k = x.find(struct.pack('>II', 0x00041800, want), k + 1)
    return H
def scan(m, start):
    S = collections.OrderedDict(); E = {}; step = []; pr = 0; vp = 0; ld = 0; base, slot, ng = m.h[14], m.h[15], len(NAMES); D = []; vplen = 0; cst = 0; fp = 0; fc = 0; lastvp = None
    cur = lambda: step[-1] if step else -1
    for a, me, V in walk(m, start):
        if isinstance(me, str): D.append((a, me)); break
        if me >= 0x20000:
            c = S.setdefault(cur(), collections.Counter()); c['ext' if me == 0x20000 else 'calls'] += 1; E.setdefault(cur(), collections.Counter())[V[0]] += 1; continue
        nonincr = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if step and step[-1] == k >> 1: step.pop()
                    if k == 3 or k == 1: break
                else: step.append(k >> 1)
            continue
        c = S.setdefault(cur(), collections.Counter())
        for i, v in enumerate(V):
            x = me if nonincr else me + 4 * i
            if x == 0x1808: 
                if v: pr = v; c['draws'] += 1; c['vpsum'] += 0
            elif x in (0x1824, 0x1814): n = (v >> 24) + 1; c['idx'] += n; c['tri'] += TRI.get(pr, lambda n: 0)(n); c['vp_x_idx'] += n * vplen; c['fpdraw'] += 0
            elif x == 0x1e9c: ld = v; vplen = 0
            elif 0xb80 <= x < 0xc00:
                if (x - 0xb80) % 16 == 12: vplen += 1; c['vpwords'] += 4
            elif x == 0x1efc: c['constloads'] += 1
            elif 0x1f00 <= x < 0x2000: c['constwords'] += 1
            elif x == 0x8e4: fp = v; c['fps'] += 1
            elif x == 0x1ea0: c['vpstart'] += 1
        c['words'] += len(V) + 1
    return S, D, E
def show(name, step=None):
    m = Mem(name); print('Kontext', ['%x' % x for x in m.h]); H = frame_start(m); print('Bildanfaenge', ['%x' % x for x in H])
    R = [(s,) + scan(m, s) for s in H]; R = [max(R, key=lambda r: sum(c['words'] for c in r[1].values()))]      # the ring still holds older pictures whose lists are gone
    for s, S, D, E in R:
        print('Anfang %x Ende' % s, [(hex(a), b) for a, b in D])
        print('%-28s %7s %8s %9s %9s %8s %8s %8s %8s %8s %8s' % ('Schritt', 'Zeichn.', 'Dreiecke', 'Indizes', 'VP-Laenge', 'VP-Ladg', 'FP-Wechs', 'Konst.', 'KB', 'Aufrufe', 'fremd'))
        for k, c in sorted(S.items()): print('%-28s %7d %8d %9d %9.1f %8d %8d %8d %8.1f %8d %8d' % (NAMES[k] if k >= 0 else '-', c['draws'], c['tri'], c['idx'], c['vp_x_idx'] / c['idx'] if c['idx'] else 0, c['vpwords'] // 4, c['fps'], c['constwords'] // 4, c['words'] * 4 / 1024, c['calls'], c['ext']))
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'take': take(a[2], a[3:]); show(a[2])
    else: show(a[2], int(a[3]) if len(a) > 3 else None)
