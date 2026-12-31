"""shcheck.py listing entry lo hi regs: every caller of entry: is one of the registers still read behind the call (without being set)?  Who refers to lo..hi (dead function)?"""
import re, sys, struct
F, ENT, LO, HI = sys.argv[1], *[int(x, 16) for x in sys.argv[2:5]]; RG = set(range(7, 17))
L = {}
for l in open(F).read().splitlines():
    m = re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{8}\s+)?(\S+)\s*(.*)$', l)
    if m: L[int(m[1], 16)] = (m[2], re.sub(r'\br(\d+)\b', r'$\1', re.split(r'\s#', m[3])[0].strip()))
A = sorted(L)
ST = {'stqd', 'stqx', 'stqa', 'stqr', 'wrch', 'heqi', 'hgti', 'hlgti', 'heq', 'hgt', 'hlgt', 'bi', 'biz', 'binz', 'bihz', 'bihnz', 'brz', 'brnz', 'brhz', 'brhnz', 'hbr', 'mtspr'}
def rw(a):
    o, t = L[a]; r = [int(x) for x in re.findall(r'\$(\d+)\b', t)]; imm = re.sub(r'\$ch\d+|\$\d+', '', t)
    if o == 'wrch': return set(int(x) for x in re.findall(r',\s*\$(\d+)', t)), set()
    if o in ('rdch', 'rchcnt'): return set(), set(r[:1])
    if o in ('lnop', 'nop', 'sync', 'dsync', 'syncc', 'stop', 'stopd', 'br', 'bra', 'hbrr', 'hbrp', 'hbra'): return set(), set()
    if o in ST: return set(r), set()
    if o in ('brsl', 'brasl', 'bisl'): return set(r[1:]), set(r[:1])
    if o in ('il', 'ila', 'ilh', 'ilhu', 'fsmbi', 'lqa', 'lqr'): return set(), set(r[:1])
    if o in ('iohl',): return set(r[:1]), set(r[:1])
    if o in ('addx', 'sfx', 'cgx', 'bgx', 'mpyhha', 'mpyhhau'): return set(r), set(r[:1])
    return set(r[1:]), set(r[:1])
def tg(a): m = re.search(r'0x([0-9a-f]+)', L[a][1]); return int(m[1], 16) if m else None
def succ(a):
    o, t = L[a]
    if o in ('br', 'bra'): return [tg(a)]
    if o in ('bi', 'stop'): return []
    if o in ('brz', 'brnz', 'brhz', 'brhnz'): return [a + 4, tg(a)]
    return [a + 4]
memo = {}
def livein(f, regs, depth=0, seen0=None):
    """which of regs does the code from f on read before it sets them (goes into called functions)"""
    k = (f, frozenset(regs))
    if k in memo: return memo[k]
    memo[k] = set(); out = set(); W = [(f, frozenset(regs))]; seen = set()
    while W:
        a, u = W.pop()
        if (a, u) in seen or a not in L or not u: continue
        seen.add((a, u)); r, w = rw(a)
        for x in r & u: out.add((x, a))
        if L[a][0] in ('brsl', 'brasl') and depth < 6:
            t = tg(a)
            for x in livein(t, u, depth + 1): out.add(x)
            u = frozenset(); continue                          # behind a call the volatile registers are gone in the old program too
        if L[a][0] == 'bisl': out.add(('pointer', a)); continue
        u = frozenset(u - w)
        for s in succ(a): W.append((s, u))
    memo[k] = out; return out
C = [a for a in A if L[a][0] in ('brsl', 'brasl', 'br') and tg(a) == ENT and not ENT <= a < ENT + 0x24]
print('callers', len(C), ['%x %s' % (a, L[a][0]) for a in C])
for a in C:
    if L[a][0] == 'br': print('tail jump at %x: the caller of that function counts' % a); continue
    b = livein(a + 4, RG); print('  %x:' % a, sorted((x, '%x' % y) for x, y in b if x != 'pointer') or 'nothing read', 'calls by pointer', ['%x' % y for x, y in b if x == 'pointer'][:3])
R = [('%x' % a, L[a]) for a in A if tg(a) is not None and LO <= tg(a) < HI and not LO <= a < HI and (L[a][0].startswith('b') or L[a][0].startswith('hb') or L[a][0].startswith('lq') or L[a][0].startswith('st'))]
K = [('%x' % a, L[a]) for a in A if L[a][0] == 'ila' and any(LO <= int(x) < HI for x in re.findall(r',\s*(\d+)$', L[a][1]))]
print('references into %x..%x from outside:' % (LO, HI), R[:8], 'ila', K[:8])
i = [a for a in A if a < LO][-1]; print('instruction in front of it:', '%x' % i, L[i], [L[x] for x in A if i - 12 <= x < i])
