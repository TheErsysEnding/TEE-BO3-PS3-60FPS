"""compact annotated view of the disassembly: v.py addr[-end] ...   (function start -> whole function)
several instructions per line, a new line at every branch target; constants (lis/addi/ori) are resolved; names from names.txt"""
import sys, pickle, bisect, re, struct
O = '@BO3@/build/wf1/r2_waitdraw/t/'
import numpy as np, mmap, json
OLD = '-o' in sys.argv
if OLD: sys.argv.remove('-o')
_n = 'dzo' if OLD else 'dz'
_f = open(O + _n + '.txt', 'rb'); _t = mmap.mmap(_f.fileno(), 0, access=mmap.ACCESS_READ)
_a = np.load(O + _n + '_a.npy', mmap_mode='r'); _s = np.load(O + _n + '_s.npy', mmap_mode='r')
B, END, starts, T, calls = pickle.load(open(O + ('meta_old.pkl' if OLD else 'meta_new.pkl'), 'rb'))
E = open('@BO3@/input/EBOOT.elf' if OLD else '@BO3@/build/patch/zm_t35s.elf', 'rb').read()
W = 64
PH = [(0x10000, 0, 0xdb36cc), (0xdd0000, 0xdc0000, 0x763dc)]
def off(a):
    for v, o, n in PH:
        if v <= a < v + n: return a - v + o
def cs(a, n=60):
    o = off(a)
    if o is None: return None
    z = E[o:o + n].split(b'\0')[0]
    if len(z) >= 3 and all(32 <= c < 127 or c in (10, 13) for c in z): return z.decode('latin1').replace('\n', '\\n')
def u32(a):
    o = off(a); return struct.unpack_from('>I', E, o)[0] if o is not None else None
NAMES = {}
def loadnames():
    try:
        for l in open('@BO3@/build/agent_main/names.txt', encoding='utf8'):
            p = l.split(None, 1)
            if len(p) == 2: NAMES[int(p[0], 16)] = p[1].strip()
    except OSError: pass
loadnames()
if not OLD:
    for k, q in json.load(open('@BO3@/build/patch/zm_t35s.parts.json'))['parts'].items():
        for n, v in (q.get('sym') or {}).items(): NAMES.setdefault(int(v, 16) if isinstance(v, str) else v, k + ':' + n)
def fend(a): i = bisect.bisect_right(starts, a); return starts[i] if i < len(starts) else END
def own(a): return starts[bisect.bisect_right(starts, a) - 1]
def lines(a, b):
    i = int(np.searchsorted(_a, a)); r = []
    while i < len(_a) and _a[i] < b:
        q = int(_s[i]); r.append((int(_a[i]), norm(_t[q:_t.find(b'\n', q)].decode('latin1')))); i += 1
    return r
def norm(t):
    t = t.split(' # ')[0].rstrip().rstrip('#').rstrip()
    m = re.match(r'ori (r\d+),(r\d+),0$', t)
    if m: return 'mr %s,%s' % (m[1], m[2])
    if t.startswith('addic r') : t = 'addi' + t[5:]
    m = re.match(r'(b\S*|bl) (.*?)0x([0-9a-f]+)$', t)
    if m: t = '%s %s%s' % (m[1], m[2], m[3])
    return t
def nm(t):
    if t in NAMES: return NAMES[t]
    if t in T: return T[t][0] + ':%x' % T[t][1]
    n = len(calls.get(t, []))
    return '%x{%d}' % (t, n)
def h(v): return ('-' if v < 0 else '') + ('%d' % abs(v) if abs(v) < 10 else '0x%x' % abs(v))
def view(a, b, width=230, out=print):
    L = lines(a, b); tg = set()
    for x, t in L:
        m = re.match(r'b(?!l |lr|ctr|la)\S* (?:cr\d,)?([0-9a-f]+)$', t)
        if m: tg.add(int(m[1], 16))
        m = re.match(r'bd\S+ (?:cr\d,)?([0-9a-f]+)$', t)
        if m: tg.add(int(m[1], 16))
    R = {}; cur = []; start = a
    def flush():
        nonlocal cur
        if cur: out('%x: ' % cur[0][0] + ' | '.join(c[1] for c in cur)); cur = []
    save = {}
    for x, t in L:
        if x in tg:
            flush(); R = {}; out('L%x:' % x)
        if t in ('nop',) or t.startswith(('mflr', 'mtlr')): continue
        p = t.split(' ', 1); op = p[0]; A = p[1].split(',') if len(p) > 1 else []
        m = re.match(r'(std|stfd|ld|lfd) (r|f)(\d+),(-?\d+)\(r1\)', t)
        if m and int(m[3]) >= 14:
            if m[1] in ('std', 'stfd') and x < a + 200 and (m[2] + m[3]) not in save: save[m[2] + m[3]] = m[4]; continue
            if m[1] in ('ld', 'lfd') and save.get(m[2] + m[3]) == m[4]: continue
        s = t
        try:
            if op == 'lis' : R[A[0]] = (int(A[1]) << 16) & 0xffffffff; continue_ = True; s = None
            elif op == 'li': R[A[0]] = int(A[1]); s = '%s=%s' % (A[0], h(int(A[1])))
            elif op == 'addi' and A[1] in R and abs(R[A[1]]) > 0xffff:
                v = (R[A[1]] + int(A[2])) & 0xffffffff; R[A[0]] = v; q = cs(v)
                s = '%s=&%x%s' % (A[0], v, ' "%s"' % q if q else (' <%s>' % NAMES[v] if v in NAMES else ''))
            elif op == 'ori' and A[1] in R:
                v = R[A[1]] | int(A[2]); R[A[0]] = v; s = '%s=#%x' % (A[0], v)
            elif op == 'mr': 
                if A[1] in R: R[A[0]] = R[A[1]]
                else: R.pop(A[0], None)
                s = '%s=%s' % (A[0], A[1])
            else:
                m = re.match(r'(\S+) ([rfv]\d+),(-?\d+)\((r\d+)\)$', t)
                if m:
                    o = int(m[3]); r = m[4]
                    if r in R and abs(R[r]) > 0xffff:
                        v = (R[r] + o) & 0xffffffff; loc = '[%x%s]' % (v, ' ' + NAMES[v] if v in NAMES else '')
                    else: loc = '%s[%s]' % (r, h(o))
                    if op.startswith(('l',)):
                        val = ''
                        if r in R and abs(R[r]) > 0xffff and op in ('lfs', 'lwz') and v < 0xdd0000 + 0x763dc and off(v) is not None:
                            q = u32(v); val = '{%g}' % struct.unpack('>f', struct.pack('>I', q))[0] if op == 'lfs' else ''
                        s = '%s=%s%s%s' % (m[2], {'lwz': '', 'lfs': '', 'ld': 'd', 'lbz': 'b', 'lhz': 'h', 'lha': 'sh', 'lwa': 'sw', 'lfd': 'd', 'lwzu': 'u!', 'lbzu': 'bu!', 'lhzu': 'hu!', 'lfsu': 'u!', 'ldu': 'du!'}.get(op, op + ' '), loc, val)
                        R.pop(m[2], None)
                        if op.endswith('u'): R.pop(r, None)
                    else: s = '%s%s=%s' % ({'stw': '', 'stfs': '', 'std': 'd', 'stb': 'b', 'sth': 'h', 'stfd': 'd'}.get(op, op + ' '), loc, m[2])
                elif op == 'bl':
                    t2 = int(A[0], 16); s = 'CALL %s' % nm(t2)
                    for k in ('r0', 'r3', 'r4', 'r5', 'r6', 'r7', 'r8', 'r9', 'r10', 'r11', 'r12'): R.pop(k, None)
                elif op in ('b',) and own(int(A[0], 16)) != own(x): s = 'TAIL %s' % nm(int(A[0], 16))
                elif op in ('bctrl', 'blrl'):
                    s = 'CALL *ctr'
                    for k in ('r0', 'r3', 'r4', 'r5', 'r6', 'r7', 'r8', 'r9', 'r10', 'r11', 'r12'): R.pop(k, None)
                else:
                    if op == 'addi': s = '%s=%s%s%s' % (A[0], A[1], '' if A[2].startswith('-') else '+', h(int(A[2])))
                    elif op == 'add': s = '%s=%s+%s' % (A[0], A[1], A[2])
                    elif op == 'subf': s = '%s=%s-%s' % (A[0], A[2], A[1])
                    elif op == 'clrldi' and A[2] == '32': s = '%s=u32 %s' % (A[0], A[1])
                    elif op in ('extsw',): s = '%s=s32 %s' % (A[0], A[1])
                    elif op in ('rldicr', 'sldi'): pass
                    if A and re.match(r'r\d+$', A[0]) and not op.startswith(('cmp', 'st', 'b', 'mt')): R.pop(A[0], None)
        except Exception as ex: s = t
        if s is None: continue
        cur.append((x, s))
        if sum(len(c[1]) + 3 for c in cur) > width or op.startswith('b') and op not in ('bl', 'bctrl'): flush()
    flush()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8', errors='replace')
    for q in sys.argv[1:]:
        if '-' in q: a, b = [int(z, 16) for z in q.split('-')]
        else: a = int(q, 16); b = fend(a)
        print('===== %x..%x (in %x) callers %s' % (a, b, own(a), ' '.join('%x' % c for c in calls.get(a, [])[:12])))
        view(a, b)
