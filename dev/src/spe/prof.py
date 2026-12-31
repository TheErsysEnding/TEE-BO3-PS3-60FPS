"""Cycles per source line of the SPE code from the rebuild: prof.py [lines]  (needs a run with PROF=@BO3_WSL@/build/spe/prof.txt)"""
import subprocess, collections, sys, os
P = [l.split() for l in open('@BO3@/build/spe/prof.txt')]; A = [p[0] for p in P]
o = subprocess.run(['wsl', '-e', '/usr/local/ps3dev/spu/bin/spu-addr2line', '-e', '@BO3_WSL@/build/spe/fpo.elf'], input='\n'.join(A), capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')).stdout.split('\n')
C = collections.Counter(); H = collections.Counter()
for (a, c, h), l in zip(P, o): k = l.split('/')[-1].split(' ')[0]; C[k] += int(c); H[k] += int(h)
S = sum(C.values()); src = {}
for k, c in C.most_common(int(sys.argv[1]) if len(sys.argv) > 1 else 30):
    f, _, n = k.partition(':')
    try: t = open('@BO3@/src/spe/' + f, encoding='utf8').read().split('\n')[int(n) - 1].strip()[:150]
    except Exception: t = ''
    print('%5.1f %%  %8d  %s  %s' % (100 * c / S, H[k], k, t))
