"""alrun.py: summary of alpha0 over the cases of mk.py: does a program change the background where the picture has alpha AL"""
import subprocess, os, pickle, collections, sys
L = pickle.load(open('@BO3@/build/wf2/attack_sprite/pd/x/cases.pkl', 'rb'))
for al in ('0', '0.000560', '0.0033613'):
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_sprite/pd && AL=%s /tmp/atksprite/alpha0 x/cases.bin' % al], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
    W = collections.defaultdict(lambda: [0, 0, 0., 0., 0])
    for l in r.split('\n'):
        q = l.split()
        if len(q) < 8: continue
        w = W[L[int(q[0])][0][0], int(q[2])]; w[0] += int(q[3]); w[1] += int(q[4]); w[2] = max(w[2], float(q[5])); w[3] = max(w[3], float(q[6])); w[4] += int(q[7])
    print('picture alpha', al)
    for (t, a), w in sorted(W.items()): print('   %s %s pixels %7d that change a background %6d, largest output alpha %.3g, largest change %.3g of 255, NaN %d' % (t, 'new' if a else 'old', *w))
