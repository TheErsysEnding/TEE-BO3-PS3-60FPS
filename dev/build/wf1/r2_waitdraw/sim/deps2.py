"""deps2.py snap [from hex] [picture hours]: which bytes do the moved block (3e93ec, 3e8050, 3e8480 + jobs r_sceneents_*, r_model_skin) and everything that runs between FROM and 41e9b4 share?
own interpreter pw/ppcrun: reads and writes byte by byte, also writes of the same value; gathered per job / main"""
import sys; D0 = '@BO3@/build/wf1/r2_waitdraw/sim/'; sys.path.insert(0, D0 + 'pw'); import ppcrun as PW; assert 'pw' in PW.__file__
sys.path.insert(0, D0); import sim; from sim import *; sim.ppcrun = PW; PW.OUT = D + 'sim/out/'
assert sys.modules['ppcrun'] is PW
sn = sys.argv[1]; FROM = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x41e8c0; S = Sim(sn, T35, order='lazy', skip=[]); m = S.m; st = {}; SEG = []; stack = ['main']
HOLD = ('fx_update', 'fx_post_update', 'fx_update_remaining', 'fx_update_portalled', 'fx_add_mark', 'fx_elemsetup', 'fx_draw', 'fx_draw_sprite_geo', 'fx_draw_trail_geo', 'r_add_bsp', 'r_add_staticmodel', 'r_add_bsp_sun', 'r_add_staticmodel_sun')
def cut():
    """what was read / written since the last cut belongs to the top of the stack"""
    if st.get('on'): SEG.append((st['phase'], stack[-1], m.wasread(), m.waswritten())); m.option('track', 2); m.option('mark', len(SEG))
run0 = S.run
def run(j):
    cut(); stack.append(S.name(j)); ok = run0(j); cut(); stack.pop(); return ok
S.run = run
def wait(m):
    c = (m.regs.r[3] & 0xffffffff) or S.m.r32(G) + 0x58; t = m.regs.r[4]; idle = 0
    while S.pair(c) > t:
        L = [j for j in S.jobs if S.can(j)]; F = [j for j in L if S.name(j) not in HOLD]; own = [j for j in L if c - 0x18 == j.mod or c == j.grp]; j = (own or F or L)[0]
        if idle > len(own): j = L[idle % len(L)]
        S.jobs.remove(j); ok = S.run(j); idle = 0 if ok else idle + 1; assert idle < 400
    return 0
m.hook(0x192ec, py=wait)
WT = [int(x, 16) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else []
if WT: open(D + 'sim/out/watch.txt', 'w').close()
for a in WT: m.option('watch', a)
def begin(m):
    if 'on' in st: return 'original'
    keep = m.regs.copy()
    for w in (0xe0ceb0, 0xe0d030, 0xe0d000, 0xe0d060): m.call(0x61e640, w)
    m.regs = keep; m.keep(); st['on'] = 1; st['phase'] = 0; m.option('track', 1); return 'original'
def end(m):
    if 'done' in st or 'on' not in st: return 'original'
    st['done'] = 1; r20 = m.regs.r[20] & 0xffffffff; st['sp'] = m.regs.r[1] & 0xffffffff; cut(); st['phase'] = 1
    m.call(0x3e93ec, r20); cut(); st['phase'] = 2; m.call(0x3e8050, 0x1c24cd0, 0x30, 0x1c24d00, 0x30); m.call(0x3e8480, r20, 0x1c24cd0, 0x1c24d00)
    for j in [j for j in S.jobs if S.name(j).startswith('r_sceneents') or S.name(j) == 'r_model_skin']: S.jobs.remove(j); S.run(j)
    cut(); raise SystemExit
m.hook(FROM, py=begin); m.hook(0x3e93ec, py=lambda m: end(m) if m.regs.lr & 0xffffffff == 0x41e9b8 else 'original')
try: S.picture()
except SystemExit: pass
import pickle; J = []
for q in S.done[-900:]: pass
pickle.dump((SEG, st.get('sp')), open(D + 'sim/out/seg_%s_%x.pkl' % (sn, FROM), 'wb')); 
if WT:
    n = 0; o = collections.OrderedDict()
    for l in open(D + 'sim/out/watch.txt'):
        if l[0] == '-': n = int(l[3:]); continue
        if n >= len(SEG): continue
        w = l.split(); k = (SEG[n][0], SEG[n][1], w[0], w[1], w[2], w[4], w[6]); o[k] = o.get(k, 0) + 1
    for k, v in o.items(): print('phase %d %-20s %s %s %s bytes pc %s lr %s  *%d' % (k + (v,)))
print(len(SEG), 'segments', collections.Counter((p, n) for p, n, r, w in SEG)); S.m.close()
