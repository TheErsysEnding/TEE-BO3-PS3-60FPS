"""regs.py: register check of the memory of lines.  (1) registers that the new readers write and the old functions do not, (2) does anybody in the four programs keep a value in one of these, or in 75..79, across a call?"""
import sys, re, subprocess; sys.path[:0] = ['@BO3@/build/wf1/spe_draw/cache', '@BO3@/build/wf1/spe_draw', '@BO3@/build/wf1/spe_draw/t']
from mk import *
NOD = re.compile(r'(st|br|bi|wrch|hbr|nop|lnop|heq|hgt|hlgt|hle|sync|dsync|stop|mtspr|iret)')
def rd_wr(t):
    """registers read, registers written of one line of the listing"""
    m = re.match(r'(\S+)\s*(.*)$', t); op = m[1]; r = [int(x) for x in re.findall(r'(?<![\w.])\$?r?(\d+)\b(?=\s*(?:,|\)|$))', ' ' + re.sub(r'0x[0-9a-f]+', '', m[2]))] if False else [int(x) for x in re.findall(r'\br(\d+)\b', m[2])]
    if op.startswith(('nop', 'lnop', 'hbrr', 'hbra', 'sync', 'dsync', 'stop')): return set(), set()
    if op.startswith(('brsl', 'brasl')): return set(), {r[0]}
    if op.startswith('bisl'): return set(r[1:]), {r[0]}
    if op.startswith(('st', 'br', 'bi', 'wrch', 'hbr', 'heq', 'hgt', 'hlgt')): return set(r), set()
    if op in ('selb', 'shufb', 'fma', 'fms', 'fnms', 'mpya', 'dfma', 'dfnms'): return set(r[1:]), {r[0]}
    if op in ('iohl', 'addx', 'sfx', 'cgx', 'bgx', 'mpyhha', 'mpyhhau'): return set(r), {r[0]}
    return set(r[1:]), {r[0]} if r else set()
def func(T, a):
    """all addresses of a function without calls, from its start, following its jumps"""
    W = [a]; S = set()
    while W:
        x = W.pop()
        while x in T and x not in S:
            S.add(x); t = T[x]; m = re.match(r'(br\w*|bi\w*)\s+(?:r\d+,)?(?:0x([0-9a-f]+))?', t)
            if m:
                if m[2] and not m[1].startswith('brsl'): W.append(int(m[2], 16))
                if m[1] in ('br', 'bi'): break
            x += 4
    return S
def listing(elf):
    X = {}
    for l in run(BIN + 'objdump.exe', '-d', elf).splitlines():
        m = re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} ){4}\s*(.*)$', l)
        if m: X[int(m[1], 16)] = re.sub(r'\$ch(\d+)', r'rch\1', re.sub(r'\$(\d+)', r'r\1', re.sub(r'\$sp\b', 'r1', re.sub(r'\$lr\b', 'r0', re.sub(r'<.*>', '', m[2]))))).split('#')[0].strip()
    return X
for p in IMG:
    r = build(p, quiet=True); T, b = load(p); N = listing(H + p + '.elf'); m = M[p]; Y = r['sym']; bad = set()
    def wr(T, S): return set().union(*(rd_wr(T[x])[1] for x in S))
    old = {k: wr(T, func(T, m[k][-1 if k == 'get4' else 0])) for k in ('get1', 'get4', 'get8', 'getw')}
    def fnew(a):
        S = set(); W = [a]
        while W:
            x = W.pop()
            while x in N and x not in S:
                S.add(x); t = N[x]; g = re.match(r'(br\w*|bi\w*)\s+(?:r\d+,)?\s*(?:0?x?([0-9a-f]+))?', t)
                if g:
                    if t.startswith('bi') and 'r39' in t: x += 4; continue            # the computed jump into the row of stores that follows
                    if g[2]: W.append(int(g[2], 16))
                    if g[1] == 'br' or g[1] == 'bi': break
                x += 4
        return S
    new = {k: wr(N, fnew(Y[k])) for k in ('cget1', 'cget4', 'cgetw')}
    for k, o in (('cget1', 'get1'), ('cget4', 'get4'), ('cget4', 'get8'), ('cgetw', 'getw')):
        d = new[k] - old[o]; print('%-24s %s writes %s, more than %s: %s' % (p, k, len(new[k]), o, sorted(d))); bad |= d
    bad |= set(range(75, 80)); bad -= {0}
    # does anybody read one of them after a call before writing it?
    q1, q2 = m['q22f88'][0], m['q23400'][0]; hits = []; ncall = 0
    for a, t in T.items():
        if not re.match(r'(brsl|bisl|bisled|brasl)\s+r0,', t): continue
        ncall += 1; W = [(a + 4, frozenset(bad))]; seen = set()
        while W:
            x, L = W.pop()
            while x in T and L and (x, L) not in seen:
                seen.add((x, L)); t2 = T[x]; R_, W_ = rd_wr(t2)
                if R_ & L: hits.append((a, x, t2, sorted(R_ & L))); L = L - R_
                if re.match(r'(brsl|bisl)\s+r0,', t2): break                             # the next call gets its own turn; arguments are 3..74
                L = L - W_; g = re.match(r'(br\w*|bi\w*)\s+(?:r\d+,)?(?:0x([0-9a-f]+))?', t2)
                if g:
                    if g[2]: W.append((int(g[2], 16), L))
                    if g[1] in ('br', 'bi'): break
                x += 4
    print('   %d calls, registers %s: read after a call before they are written: %s' % (ncall, sorted(bad), [('%x' % a, '%x' % x, t, r) for a, x, t, r in hits[:12]]))
