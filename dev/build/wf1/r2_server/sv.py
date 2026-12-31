"""sv.py: the finished program zm_t35s.elf with the memory of a snapshot; whole server frames, own hooks.   import sv; m = sv.mk('fire'); r = sv.frame(m)"""
import sys, os, json, time, struct, collections
os.environ.setdefault('PPCDEV', '@BO3@/src/ppc'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zmt35s')
sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf1/replay']
from run_sv import *; import real, numpy as np
sys.stdout.reconfigure(encoding='utf8', errors='replace')
NEW = '@BO3@/build/patch/zm_t35s.elf'; OLD = '@BO3@/build/patch/zm_all10.elf'
def segs(p):
    f = open(p, 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]; R = []
    for i in range(3):
        t, fl, o, v, q, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, h + 56 * i)
        if t == 1 and ms: R.append((v, f[o:o + fs], ms))
    return R
def diffs(new=NEW, old=OLD):
    S0, S1 = segs(old), segs(new); B = []; MAP = []
    for v, b, ms in S1:
        o = next((x for x in S0 if x[0] == v), None)
        if not o: MAP.append((v & ~0xffff, (len(b) + 0xffff) & ~0xffff)); B.append((v, b)); continue
        n = max(len(b), len(o[1])); x = np.frombuffer(b + bytes(n - len(b)), 'u1'); y = np.frombuffer(o[1] + bytes(n - len(o[1])), 'u1'); D = np.nonzero(x != y)[0]
        if len(D): c = np.split(D, np.nonzero(np.diff(D) > 64)[0] + 1); B += [(v + int(q[0]), x[q[0]:q[-1] + 1].tobytes()) for q in c]
        if ms > o[2]: B.append((v + o[2], bytes(ms - o[2])))
    return B, MAP
PJ = json.load(open('@BO3@/build/patch/zm_t35s.parts.json'))
SYM = {}
for n, q in PJ['parts'].items():
    for k, v in (q.get('sym') or {}).items(): SYM.setdefault(int(v, 16) if isinstance(v, str) else v, n.split('_')[-1] + ':' + k.lstrip('.'))
def mk(snap, new=True, who='server', clean=0, prebuild=True, extra=()):
    real.SNAP = '@BO3@/logs/snap/' + snap
    if who == 'main': m = mainthread(ms=25)
    else: m = server()
    seen = []; quiet(m, seen); m.option('tbstep', 0); m.seen2 = seen
    if who == 'main': m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.hook(0xd4a2c8, stop=True); m.hook(0x9653f4, ret=0); x = m.r32(0xe04b90) + 0x2f4c; m.w32(x, m.r32(x) + 20)
    S0 = segs(OLD); m.write(S0[0][0], S0[0][1])
    if new:
        B, MAP = diffs()
        for a, n in MAP: m.map(a, n)
        for a, b in B: m.write(a, b)
        m.symbols({n: v for v, n in SYM.items() if not n.split(':')[1].startswith('L')}, True)
    for a, b in extra: m.write(a, b)
    if clean: m.option('cleanstack', 1)
    m.option('strict', 1); m.keep()
    if new and prebuild:
        for n, q in PJ['parts'].items():
            for k, v in (q.get('sym') or {}).items():
                if k == '.sb_build': m.call(int(v, 16) if isinstance(v, str) else v, check=False)
        m.keep()
    return m
def frame(m, limit=10 ** 8, dt=50): return m.call(0x328340, m.r32(0x1744a00 + 2412) + dt, limit=limit, check=False)
