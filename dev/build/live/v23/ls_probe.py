import sys
sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim')
from sim import Sim, SPUOPT

ELF = '@BO3@/build/patch/zm_t42s.elf'
TARGETS = {
    'model_skel':            0x4000 + 55936,
    'dobj_skin':             0x4000 + 65664,
    'dobj_skel':             0x4000 + 55552,
    'r_add_staticmodel':     0x4000 + 25888,
    'r_add_staticmodel_sun': 0x4000 + 21664,
}

# Only 2 Sim passes total (fire + r20c), and probe a fixed candidate window [lo..hi] per module!
# Check [lo..hi] using SPUOPT 7/8/9 (just 3 calls per job, super fast!)
CAND = {
    'model_skel':            (0x2c000, 0x3b000),
    'dobj_skin':             (0x31000, 0x3b800),
    'dobj_skel':             (0x30000, 0x3b000),
    'r_add_staticmodel':     (0x1c000, 0x38000),
    'r_add_staticmodel_sun': (0x1c000, 0x38000),
}

for snap in ('fire', 'r20c'):
    S = Sim(snap, ELF, order='lazy', skip=[])
    orig_spu = S.spu
    stats = {k: [0, 0x40000, 0] for k in TARGETS} # count, first_touched_min, last_touched_max
    def wrap_spu(j, prog, size, a, _orig=orig_spu):
        nm = S.name(j)
        if nm in CAND:
            lo, hi = CAND[nm]
            S.m.call(SPUOPT, 7, lo, hi)
            r = _orig(j, prog, size, a)
            f = S.m.call(SPUOPT, 8, lo, hi).r3 & 0xffffffff
            l = S.m.call(SPUOPT, 9, lo, hi).r3 & 0xffffffff
            st = stats[nm]
            st[0] += 1
            if f < st[1]: st[1] = f
            if l > st[2]: st[2] = l
            return r
        return _orig(j, prog, size, a)
    S.spu = wrap_spu
    S.picture()
    print(f'=== {snap} ===', flush=True)
    for nm, (lo, hi) in CAND.items():
        n, f, l = stats[nm]
        untouched = (f == hi and l == lo)
        print(f'  {nm:24s} jobs={n:3d} probe={lo:#x}..{hi:#x} untouched={untouched} first={f:#x} last={l:#x}', flush=True)
