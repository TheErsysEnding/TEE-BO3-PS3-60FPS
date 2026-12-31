"""t_chk.py [names]: deliberate mistakes for chk.py: every program of the present part gets hundreds of single mistakes (swizzle, sign, |x|, mask, saturation, half/full, register, operation, condition, constant, instruction left out / exchanged);
all of them run in one C program on a small domain; what is not found there gets the quick check of chk.py; the rest is listed (these must be mistakes that change nothing)."""
import sys, struct, os, json, random, subprocess; NAMES = sys.argv[1:]; sys.argv = ['x']; HERE = '@BO3@/build/wf2/attack_post/fp/'; sys.path[:0] = [HERE, '@BO3@/build/wf2/post']
import chk; from fx import text
SW = chk.SW; rnd = random.Random(11)
def split(b):
    P, n = chk.decode(b); L = []; o = 0
    for i in P: w = [SW(x) for x in struct.unpack_from('>4I', b, o)]; o += 16; k = i['k']; o += 16 if k else 0; L.append((w, list(k) if k else None))
    return L
def join(L):
    b = b''; L = [(list(w), k) for w, k in L]
    for n, (w, k) in enumerate(L): w[0] = w[0] & ~1 | (n == len(L) - 1); b += struct.pack('>4I', *[SW(x) for x in w]) + (struct.pack('>4I', *[SW(x) for x in k]) if k else b'')
    return b
def mutants(b):
    L = split(b); P = chk.decode(b)[0]; M = []
    def add(t, n, f):
        Q = [(list(w), list(k) if k else None) for w, k in L]; f(Q); c = join(Q)
        if c != join(L): M.append(('%d %s: %s' % (n, P[n]['op'], t), c))
    for n, i in enumerate(P):
        op = i['op']; tex = op in ('TEX', 'TXL')
        if op in ('NOP', 'FENCT', 'FENCB'): continue
        def x(t, w, v): add(t, n, lambda Q: Q[n][0].__setitem__(w, Q[n][0][w] ^ v))
        for q, s in enumerate(i['src']):
            for p in ([0, 1] if tex and q == 0 else [0] if tex else chk.usedcomp(i, q)): d = 1 + rnd.randrange(3); x('source %d component %d swizzle' % (q, p), 1 + q, d << 9 + 2 * p)
            x('source %d sign' % q, 1 + q, 1 << 17); x('source %d |x|' % q, 1 + q, 1 << (29, 18, 18)[q])
            if s['t'] == 0: x('source %d register' % q, 1 + q, 1 << 2); x('source %d half/full' % q, 1 + q, 1 << 8)
        for c in i['mask']: x('mask without %d' % c, 0, 1 << 9 + c)
        x('saturation', 0, 1 << 31)
        if not i['none']: x('target register', 0, 1 << 1); x('target half/full', 0, 1 << 7)
        if i['setcc']: x('sets no condition', 0, 1 << 8)
        if i['cond'] != 7:
            for v in range(8):
                if v != i['cond']: x('condition %d' % v, 1, (v ^ i['cond']) << 18)
            for c in i['mask']: x('condition swizzle %d' % c, 1, 1 + rnd.randrange(3) << 21 + 2 * c)
        code = {v[0]: k for k, v in chk.OPN.items()}
        for a in {'MIN': ['MAX'], 'MAX': ['MIN'], 'SLT': ['SLE', 'SGE'], 'SLE': ['SLT', 'SGT'], 'SGE': ['SGT', 'SLT'], 'SGT': ['SGE', 'SLE'], 'ADD': ['MUL', 'MIN'], 'MUL': ['ADD'], 'DP2': ['DP3'], 'DP3': ['DP2', 'DP4'], 'DP4': ['DP3'], 'EX2': ['LG2'], 'LG2': ['EX2']}.get(op, []): x('as ' + a, 0, (code[op] ^ code[a]) << 24)
        for p in (0, 1, 2):
            if p != i['prec']: x('precision %d -> %d%s' % (i['prec'], p, ' (target is 16 bit)' if i['h'] else ''), 0, (p ^ i['prec']) << 22)
        if i['k']:
            for c in sorted({s['sw'][p] for q, s in enumerate(i['src']) if s['t'] == 2 for p in ([0, 1] if tex and q == 0 else [0] if tex else chk.usedcomp(i, q))}):
                for t, m in (('last bit', 1), ('2^-12', 1 << 11), ('sign', 1 << 31), ('half', 1 << 23)): add('constant %d %s' % (c, t), n, lambda Q: Q[n][1].__setitem__(c, Q[n][1][c] ^ m))
        if len(L) > 1: add('left out', n, lambda Q: Q.pop(n))
        if n + 1 < len(L) and P[n + 1]['op'] not in ('NOP', 'FENCT', 'FENCB'): add('exchanged with the next', n, lambda Q: Q.__setitem__(slice(n, n + 2), Q[n:n + 2][::-1]))
    return M
def many(name, L, tag='mm', dom=None):
    """all programs of L in one C program; list of results"""
    ref = chk.decode(chk.orig(name))[0]; units = chk.PROG[name][3]; d = dict(STEP=1021, CSTEP=64, RAND=30000, MSTEP=256, GLOWONLY=int(name == 'cn'), SW_=960, SH_=720, OUTR=int(chk.PROG[name][4] == 'R'), CTOL='2e-6', ISTEP=29); d.update(dom or {})
    if name == 'fx': d['FXPRE'] = 1
    A, B = chk.MAIN.split('int main'); g = [chk.gen(chk.decode(b)[0], 'np%d' % k, units, 1) for k, b in enumerate(L)]
    c = ''.join('#define %s %s\n' % x for x in d.items()) + '#include "fpeq.h"\n' + chk.TEXC + A.replace('%d', '0', 1).replace('%%', '%') + chk.DOM[name].replace('i <= 1020; i++', 'i <= 1020; i += ISTEP') + chk.gen(ref, 'refp', units, 0) + '\n' + '\n'.join(g) + '\nstatic void (*NP[])(const In *, float *, float *) = {%s};\nstatic int cur; static void newp(const In *i, float *h, float *r) { NP[cur](i, h, r); }\n' % ', '.join('np%d' % k for k in range(len(L)))
    c += 'int main(void) { for (cur = 0; cur < %d; cur++) { nn = ns = bad = badsp = nmiss = tiny = 0; mxd = mxd2 = relmax = cdif = 0; memset(ulp, 0, sizeof ulp); rs = 88172645463325252ull; cases(); printf("%%d %%llu %%llu %%.6g %%.6g %%.4g %%llu %%.4g\\n", cur, (unsigned long long)bad, (unsigned long long)badsp, mxd, mxd2, relmax, (unsigned long long)ulp[5], cdif); } }\n' % len(L)
    f = 'x_%s_%s' % (name, tag); open(HERE + f + '.c', 'w', newline='\n').write(c); s = 'cd @BO3_WSL@/build/wf2/attack_post/fp && gcc -O1 -w -ffp-contract=off %s -o /tmp/%s %s.c -lm && /tmp/%s; rm -f /tmp/%s' % (chk.MODELS[1][1], f, f, f, f)
    r = subprocess.run(['wsl', '-e', 'sh', '-c', s], capture_output=True, text=True, stdin=subprocess.DEVNULL, env={**os.environ, 'MSYS_NO_PATHCONV': '1'}); os.remove(HERE + f + '.c'); R = [l.split() for l in r.stdout.splitlines()]; assert len(R) == len(L), r.stderr[-900:] + r.stdout[-300:]
    return [(int(x[1]), int(x[2]), float(x[3]), float(x[4]), float(x[5]), int(x[6]), float(x[7])) for x in R]
if __name__ == '__main__':
    D = chk.frompart('@BO3@/build/wf2/attack_post/fixp.S')
    for name in NAMES or ('fz', 'cn', 'cc', 'fx'):
        ref = chk.decode(chk.orig(name))[0]; M = mutants(D[name]); form = []; R = []
        for t, b in M:
            try: P, size = chk.decode(b); E = [e for e in chk.static(name, P, size, ref)[0] if 'must stay free' not in e]; chk.gen(P, 'q', chk.PROG[name][3], 1)
            except (chk.Bad, KeyError, IndexError) as e: E = [str(e)]
            (form if E else R).append((t, b))
        hi = chk.PROG[name][4] == 'H'; left = []
        for a in range(0, len(R), 100):
            part = R[a:a + 100]
            for (t, b), r in zip(part, many(name, [b for t, b in part])):
                if (r[0] == 0) if hi else (r[4] <= 6e-7 and r[5] == 0): left.append((t, b, r))
        print('%s: %d mistakes, %d found by the form, %d by the small calculation, %d left' % (name, len(M), len(form), len(R) - len(left), len(left)))
        if left:
            K = {}; second = many(name, [b for t, b, r in left], dom=dict(STEP=17, CSTEP=16, RAND=1500000 // max(1, len(left) // 20), MSTEP=64, ISTEP=7))
            for (t, b, _), r in zip(left, second):
                if (r[0] == 0) if hi else (r[4] <= 6e-7 and r[5] == 0): K.setdefault(t.split(': ', 1)[1].split(' ', 2)[0] + ' ' + ('|x|' if '|x|' in t else t.split(': ', 1)[1].split(' ', 1)[-1]), []).append(t.split(':')[0] + ('' if not r[1] or not hi else ' (inf/nan: %d different)' % r[1]))
            for k, v in K.items(): print('   not found: %-46s %s' % (k, ', '.join(v)))
