"""table for the corrected converter new/vpregen.c out of the operation lists and orders of the author (superops.py, sched_*.pkl), with the proved pairs old formula / new formula for every kind of program: mktab2.py dual5 safe5"""
import sys, struct, subprocess, os; sys.path[:0] = ['@BO3@/build/wf2/attack_vp/src_vp', '@BO3@/build/wf2/attack_vp/src_vp/c']; A = sys.argv[1:]; sys.argv = ['x']; H = '@BO3@/build/wf2/attack_vp/'
from mktab import *
def sh(c): r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_vp && ' + c], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-3000:]; return r.stdout
def tools(ship): sh('gcc -O2 -w %s -c -o api_mk.o api.c && g++ -O2 -w -o mk mk.cpp api_mk.o -lquadmath' % ('-DSHIP' if ship else ''))
fb = lambda fs: sum(1 << FEAT.index(f) for f in fs)
C = []                                                       # candidates: every formula in every kind of program that could have it
for v, a, l in LABEL:
    for x in l.split(','):
        o, f = x.split(); f = f.split('+')
        if v == 'K' and 'HZ' in f: continue                  # figures with a scaled depth stay as they are
        for k in ([1, 2, 3] if all(q in COMMON for q in f) else [KIND[v]]): C.append((k, OUT.index(o), fb(f), a))
hp = {k: [c for c in C if c[0] == k and c[1] == 0] for k in (1, 2, 3)}
for fn in A or ['exact5']:
    SH = fn.startswith('exact'); OD = H + ('ship/' if SH else 'new/'); tools(SH)                       # exact = the version to ship, the others = the one with the switch
    L3 = []                                                  # lists, exactly as in the table of the author
    for v in 'SKR':
        L = [q for q in order(v, fn) if v != 'K' or (set(q[1]) | set(q[2])) - {'HZ'}]; lit = SO.LIT[v]; w = [len(L), len(lit)] + [u32(float(x)) for k in sorted(lit) for x in lit[k]]
        for i, nv, nq, no in L: i.end = 0; assert len(no) < 2; w += [*encode(i), fb(nv) | (FEAT.index(list(no)[0]) + 1 << 24 if no else 0), fb(nq)]
        L3.append(w)
    b = bones(); b[0] = assemble('MUL R3, v.t7, c[369].x ; BRB -> 0 bit1=0'); t = texway(14)
    for i in b + t: i.end = 0
    L3.append([len(b)] + [x for i in b for x in encode(i)]); L3.append([len(t)] + [x for i in t for x in encode(i)])
    def table(E, lines=(0, 0, 0)):
        T = [len(E)]; at = 12 + 5 * len(E)
        for w in L3: T.append(at); at += len(w)
        return T + [x for h in lines for x in (h >> 32, h & 0xffffffff)] + [x for e in E for x in e] + [x for w in L3 for x in w]
    raw = table([]); open(H + 'raw.bin', 'wb').write(struct.pack('<%dI' % len(raw), *raw))
    open(H + 'cand.txt', 'w', newline='\n').write(''.join('%d %d %x %x %x\n' % (k, o, f, 0 if o == 0 else hp[k][0][2], a) for k, o, f, a in C))
    ln = sh('./mk v19.bin raw.bin cand.txt cand.out').split(); assert ln[0] == 'LINES'; print('bone lines', ln[1:]); ln = [int(x, 16) for x in ln[1:4]]; E = []; seen = {}
    for l in open(H + 'cand.out'):
        k, o, f, a, ok, h0, h1, why = l.split(None, 7); k = int(k); o = int(o); f = int(f, 16)
        if ok != '1': print('  kind %d %s features %06x: left out (%s)' % (k, OUT[o], f, why.strip())); continue
        if 'together' in why: print('  kind %d %s features %06x: only %s' % (k, OUT[o], f, why.strip()))
        if (k, o, h0) in seen: assert seen[k, o, h0] == (f, h1); continue
        seen[k, o, h0] = (f, h1); h0 = int(h0, 16); h1 = int(h1, 16); E.append((h0 >> 32, h0 & 0xffffffff, k << 28 | o << 24 | f, h1 >> 32, h1 & 0xffffffff))
    T = table(sorted(E, key=lambda e: (e[2] >> 24 & 15, e[2] >> 28)), ln); open(OD + 'tab_%s.bin' % fn, 'wb').write(struct.pack('>%dI' % len(T), *T)); print(fn, 'table %d bytes, %d formulas' % (4 * len(T), len(E)), collections.Counter(e[2] >> 28 for e in E))
    s = open(OD + 'hook.S').read() + '# our own instructions for the new vertex programs, form %s, made by mktab2.py\n .align 2\nvp_table:\n' % fn + ''.join(' .long %s\n' % ','.join('%#x' % x for x in T[i:i + 12]) for i in range(0, len(T), 12)); open(OD + 'vphook_%s.S' % fn, 'w', newline='\n').write(s)
