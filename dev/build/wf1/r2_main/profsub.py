"""profsub.py snap fn [top] : profile (model) of the functions below fn in a whole picture: only while fn runs"""
import sys; sys.stdout.reconfigure(encoding='utf8', errors='replace'); from base import *
snap, fn, top = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3]) if len(sys.argv) > 3 else 50
m = mk(snap, 'main'); m.costs('game'); m.option('mode', 2); MS = 3192e3; P = {}
def before(m):
    m.clearprofile(); lr = m.regs.lr & 0xffffffff; k = m.regs; r = m.call(fn, *[k.r[i] for i in range(3, 11)], regs={'f1': k.f[1], 'f2': k.f[2], 'f3': k.f[3]}, check=False); f = m.profile().functions(); P.setdefault('n', []).append(r.n)
    for x in f: q = P.setdefault(x[0], [0, 0, 0, 0]); q[0] += x[2]; q[1] += x[1]; q[2] += x[4]; q[3] += x[6]
    return r.r3
m.hook(fn, py=before, args=0, log=False) if 0 else None
# the hook on fn itself would catch the nested call: use the call sites
import struct
st = [0]
def h(m):
    if st[0]: return 'original'
    st[0] = 1; k = m.regs.copy(); m.clearprofile(); r = m.call(fn, *[k.r[i] for i in range(3, 11)], check=False); st[0] = 0; f = m.profile().functions(); P.setdefault('n', []).append(r.n)
    for x in f: q = P.setdefault(x[0], [0, 0, 0, 0]); q[0] += x[2]; q[1] += x[1]; q[2] += x[4]; q[3] += x[6]
    m.regs = k; return r.r3
m.hook(fn, py=h, args=0, log=False); r = go(m, 'main', snap); n = P.pop('n'); print(snap, 'whole', r.n, m.where(r)[:50], 'calls of fn', n); tot = sum(q[0] for q in P.values()); print('%d instructions, %.3f ms by the model' % (sum(n), tot / MS))
for f, q in sorted(P.items(), key=lambda x: -x[1][0])[:top]: print(' %-44s own %7.3f  instr %7d  calls %6d  incl %7.3f' % (m.name(f)[:44], q[0] / MS, q[1], q[2], q[3] / MS))
