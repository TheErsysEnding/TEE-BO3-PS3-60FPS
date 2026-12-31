"""prepass.py: what does the depth job (list 29) do with the figures, which it never draws? the list with the 2 prepass bits of the figure keys = 0 against the recorded one: draws, state, words, time"""
import sys, collections; sys.dont_write_bytecode = True
src = open('@BO3@/build/wf2/sim/near/near_jobs.py', encoding='utf8').read(); sys.argv = ['x']; exec(src[:src.index("T0 = 0; bad = 0")]); T0 = 0
def cmds(f, t, fb):
    V_.w = lambda a: fb if a == 0xe0be58 else W0(a); m = Mem2(OUT + f); start = V_.w(fb + 0xda2d0 + 128 + 48 * t + 8); Q, _ = c.records(m, t); L = []
    for a, me, V in c.walk(m, start, Q):
        if isinstance(me, str): break
        L.append((me & 0xffff if me < 0x20000 else me, V))
    return L
for s, view, fb, sw in S:
    snap(s); V_.w = W0; r = W0(int(view, 16) + 1904) + 96; p = W0(r); n0 = W0(r + 4); rec = [(W0(p + 8 * i), W0(p + 8 * i + 4)) for i in range(n0)]; sh = 'cd %scond/run || exit 1\n' % W
    print(s, 'prepass bits of list 2 (kind, bits):', dict(collections.Counter((h >> 20 & 15, h >> 24 & 3) for h, l in rec)))
    for nm, f in (('o', lambda h: h), ('z', lambda h: h & ~0x3000000 if h >> 20 & 15 in (7, 8) else h)):
        pk = [sw] + ['%x=%x' % (p + 8 * i, f(h)) for i, (h, l) in enumerate(rec)]
        for job, t in (('dold19', 29), ('dc19', 29), ('lold19', 2)): sh += 'VIEW=%s POKE=%s /tmp/simcond/%s @BO3_WSL@/logs/snap/%s/mem.bin %snear/out/%s_%s_%s_%d.bin %d | tail -1 | cut -c1-150 | sed "s/^/  %s %s: /"\n' % (view, ','.join(pk), job, s, W, job, s, nm, t, t, job, nm)
    open(OUT + 'run.sh', 'w', newline='\n').write(sh); print(subprocess.run(['wsl', '-e', 'sh', W + 'near/out/run.sh'], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.rstrip())
    for job in ('dold19', 'dc19'):
        A, na, ea = walk('%s_%s_o_29.bin' % (job, s), 29, fb); B, nb, eb = walk('%s_%s_z_29.bin' % (job, s), 29, fb); same = len(A) == len(B) and all(x['ind'] == y['ind'] and x['rep'] == y['rep'] for x, y in zip(A, B)); D = [(x['pos'], compare(x, y)[0]) for x, y in zip(A, B)] if same else []; print('  %s: draws %d / %d the same: %s, that read another state: %d, words %d -> %d, end %s %s' % (job, len(A), len(B), same, sum(1 for _, d in D if d), na, nb, ea, eb), [x for x in D if x[1]][:3])
        a, b = cmds('%s_%s_o_29.bin' % (job, s), 29, fb), cmds('%s_%s_z_29.bin' % (job, s), 29, fb); ca, cb = collections.Counter(m for m, _ in a), collections.Counter(m for m, _ in b); print('    commands that are missing with prepass 0:', {hex(k): v for k, v in (ca - cb).items()}, 'new ones:', {hex(k): v for k, v in (cb - ca).items()})
