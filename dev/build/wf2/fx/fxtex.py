import sys, numpy as np, collections; from PIL import Image; from tx import *; import frame as F
rec = sys.argv[1]; st = int(sys.argv[2]); m = F.Mem(rec); z, R = F.load(rec); k = np.where((z['step'] == st) & (z['kind'] != 9))[0]; seen = {}
for n, i in enumerate(k):
    r = R[i]; o = []
    for u in range(16):
        t = info(r, u)
        if not t['on'] or not t['w']: continue
        o.append('%d:%x/%02x %dx%d%s' % (u, t['off'], t['fmt'], t['w'], t['h'], '' if t['dim'] == 2 else ' dim%d' % t['dim'])); seen.setdefault((t['off'], t['fmt'], t['w'], t['h']), (i, u))
    print(n, ' '.join(o))
