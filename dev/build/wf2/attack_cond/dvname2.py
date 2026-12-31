"""dvname2.py: start value of the name hash of the settings (from known names) and a guess for the names of the three switches"""
import sys, json, itertools; sys.path.insert(0, 'src/ppc'); import ppcrun
D = json.load(open('build/dvars.json')); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20'); inv = pow(0x1000193, -1, 1 << 32)
S = {}
for n, (a, t, v) in D.items():
    if not m.mapped(a, 4): continue
    x = m.r32(a)
    for f in (0, 1):
        y = x * inv & 0xffffffff if f else x
        for c in reversed(n.lower().encode()): y = (y * inv & 0xffffffff) ^ c
        S.setdefault((f, y), []).append(n)
print([(k, len(v)) for k, v in S.items()][:6]); m.close()
best = max(S, key=lambda k: len(S[k])); f, st = best; print('start %x final %d in %d of %d names' % (st, f, len(S[best]), len(D)))
def h(s, st=st, f=f):
    x = st
    for c in s: x = ((c ^ x) * 0x1000193) & 0xffffffff
    return x * 0x1000193 & 0xffffffff if f else x
W = {0x063d257b, 0xbb01d0f4, 0xdd3c2933, 0xbde200e6}
wd = 'dual play view simul stereo 3d split screen splitscreen full fullscreen letter box letterbox pillar pillarbox border borders black bars wide widescreen expand expanded horizontal vertical half width squeeze squash aspect clear once side sides sbs by enable enabled active mode glasses swap eye only optimize debug test stretch top bottom partial render draw frame lite extracam cam anaglyph interlace interlaced hdmi tv display output eyes left right players player two 2 local client clients screens separate common ui hud blackbar background bg safe area ratio 16 9 4 43 169 scale scaled force default allow disable use'.split()
P = ['r_', 'cg_', 'ui_', '', 'com_', 'splitscreen_', 'r_dual', 'r_stereo', 'r_split', 'r_splitscreen', 'r_dualplay', 'r_3d']
n = 0
for p in P:
    for k in (1, 2, 3, 4):
        if k == 4 and p != 'r_': continue
        for t in itertools.product(wd, repeat=k) if k < 3 else []:
            for sep in ('', '_'):
                s = p + sep.join(t); n += 1
                if h(s.encode()) in W: print('%x' % h(s.encode()), s)
print(n, 'tried')
