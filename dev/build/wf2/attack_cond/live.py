"""live.py: do the callers of the four helper functions use a volatile register ($2..$79) behind the call that they have set in front of it? (the shorter helpers use other registers than the old ones)
Follows every path from the return address to the end of the function; a call ends the interest in all volatile registers."""
import sys, re; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import sdis
RW = {'iohl', 'addx', 'sfx', 'cgx', 'bgx', 'mpyhha', 'mpyhhau', 'dfma', 'dfms', 'dfnma', 'dfnms'}
def du(t):
    """(written, read) registers of an instruction"""
    o, _, x = t.partition(' '); r = [int(v) for v in re.findall(r'\$(\d+)', x)]; 
    if o in ('nop', 'lnop', 'stop', 'sync', 'dsync', 'hbrr', 'hbra', 'hbrp', 'br', 'bra'): return [], []
    if o.startswith('stq') or o.startswith('hbr') or o.startswith('bi') and o not in () or o in ('brz', 'brnz', 'brhz', 'brhnz') or o.startswith('h') and o[1:4] in ('eq', 'eqi', 'gt', 'gti', 'lgt') or o == 'wrch' or o in ('heq', 'heqi', 'hgt', 'hgti', 'hlgt', 'hlgti'): return [], r
    if o == 'rdch' or o == 'rchcnt': return r[:1], []
    if o in ('brsl', 'brasl'): return r[:1], []
    if o == 'bisl': return r[:1], r[1:]
    return r[:1], (r if o in RW else r[1:])
def scan(P, call):
    L = P; seen = set(); bad = set(); W = [(call + 4, frozenset())]
    while W:
        a, wr = W.pop()
        while True:
            if (a, wr) in seen or a not in L: break
            seen.add((a, wr)); t = L[a][0]; o = t.split(' ')[0]; w, r = du(t)
            for x in r:
                if 2 <= x <= 79 and x not in wr: bad.add((a, x, t))
            wr = wr | {x for x in w if 2 <= x <= 79}
            if o in ('bi', 'iret', 'stop'): break
            if o in ('brsl', 'bisl', 'brasl'): break       # from here on nothing volatile may live
            m = re.search(r'0x([0-9a-f]+)$', t)
            if o == 'br': a = int(m[1], 16); continue
            if o in ('brz', 'brnz', 'brhz', 'brhnz') and m: W.append((int(m[1], 16), wr))
            a += 4
    return sorted(bad)
for p, S in (('depth', (0x968, 0x9f8, 0xaa0, 0xb48)), ('lit', (0x1838, 0x18c8, 0x1970, 0x1a18))):
    L = sdis.load(p); n = 0; b = []
    for a in sorted(L):
        m = re.match(r'brsl \$0,0x([0-9a-f]+)$', L[a][0])
        if m and int(m[1], 16) in S: n += 1; q = scan(L, a); b += [(hex(a), hex(x), r, t) for x, r, t in q]
    print(p, 'calls of the helpers', n, '; volatile registers used behind them without being set again:', b if b else 'none')
    # test of the tool itself: the same question behind an instruction that is no call must find something
    k = [a for a in sorted(L) if L[a][0].startswith('brsl $0,') ][40:44]; print('   control (the instruction in front of four other calls):', [len(scan(L, a - 8)) for a in k])
