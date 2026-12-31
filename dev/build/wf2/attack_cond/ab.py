"""ab.py: part A (repaired) and part B together in one job: builds Dab and Lab, runs lists 29 and 2, and compares: with B the draws, counters and conditions of A must stay as they are (list 29: only the counters of small walls fall away; list 2: byte for byte)"""
import sys, subprocess, os, json; sys.dont_write_bytecode = True; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import mk
A = mk.A; B = {'depth': ['bf0=5c010353', 'c14=5934c3d3'], 'lit': ['1ac0=5c010353', '1ae4=5934c3d3']}; W = {p: mk.words(p)[0] for p in mk.IMG}
if 'build' in sys.argv:
    for p, k in (('depth', 'D'), ('lit', 'L')):
        f = ['+' + A + 'obj/%s_%s.bin@%x' % (q, p, k2) for q, k2 in (('c', mk.ORG[p]), ('m', mk.MORE[p]))] + ['%x=%08x' % (a, n) for a, _, n in W[p][-4:]] + B[p]
        r = subprocess.run([sys.executable, A + 'mkjob.py', p, k + 'ab'] + f, capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(k + 'ab', (r.stdout + r.stderr).strip().split('\n')[-1])
    open(A + 'ab.sh', 'w', newline='\n').write('''cd @BO3_WSL@/build/wf2/attack_cond/run; W=/tmp/ac; O=../out/b
for s in "r20 1b7e510 39d7000c" "fire 1b7ef40 39d4000c"; do set -- $s; M=@BO3_WSL@/logs/snap/$1/mem.bin
for x in Dm Dab; do VIEW=$2 $W/$x $M $O/${x}_$1_$2_29.bin 29 | tail -1; done; for x in Lm Lab; do VIEW=$2 POKE=$3=1 $W/$x $M $O/${x}_$1_$2_2.bin 2 | tail -1; done; cmp $O/Lm_$1_$2_2.bin $O/Lab_$1_$2_2.bin && echo "$1 list 2 with A: the same with and without B"; done
''')
    print(subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/attack_cond/ab.sh'], stdin=subprocess.DEVNULL, capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')).stdout)
import chk; from chk import *
chk.D = A + 'out/b/'
for s, view, fb in (('r20', '1b7e510', 0x1a8ac80), ('fire', '1b7ef40', 0x1997400)):
    snap(s); lo = 28672 if fb & 128 else 16384; X = {}
    for x in ('Dold', 'Db', 'Dm', 'Dab'): a, e, end, nw, m = walk(x, s, view, 29, fb); r, w = group(a, e); X[x] = (a, r, nw); assert not w
    g = {x: [(q['ind'], q['prim'], q['C'], {k: v for k, v in q['st'].items()}) for q in X[x][0]] for x in X}
    ours = lambda x: {k: v for k, v in X[x][1].items() if lo <= v[1] < lo + 4096}; game = lambda x: {k: v for k, v in X[x][1].items() if not lo <= v[1] < lo + 4096}
    print(s, 'draws', {x: len(X[x][0]) for x in X}, '; A with and without B: same geometry, constants, state', g['Dm'] == g['Dab'], '; our counters the same', ours('Dm') == ours('Dab'), len(ours('Dab')), '; counters of the game = those of B alone', game('Dab') == game('Db'), len(game('Dab')), 'of', len(game('Dold')), '; words', {x: X[x][2] for x in X})
