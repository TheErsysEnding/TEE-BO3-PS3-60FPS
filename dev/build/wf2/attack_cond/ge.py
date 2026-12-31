"""ge.py rec: step 12 with GREATER (recorded) against GREATER OR EQUAL: pixels counted per draw; which counters are 0 only because of equal depth"""
import sys, json, subprocess, os, collections; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import walk
O = '@BO3@/build/wf2/attack_cond/out/'
def st(n): J = json.load(open(O + n + '.json')); return {(d['step'], d['draw']): d for d in (dict(zip(J['cols'], x)) for x in J['draws'])}
for rec in sys.argv[1:] or ['frame2', 'frame3']:
    r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/sim/run.sh', '../../../logs/snap/%s/frame.cmd' % rec, '-set', '12:a6c=206', '-statb', '@BO3_WSL@/build/wf2/attack_cond/out/%s_ge' % rec, '-stat', '@BO3_WSL@/build/wf2/attack_cond/out/%s_gt' % rec], stdin=subprocess.DEVNULL, capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    print(rec, [l for l in r.stdout.split('\n') if 'RESULT' in l]); a, b = st(rec + '_gt'), st(rec + '_ge'); T = walk.load(rec); D = T['draws']
    key = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680), d['mat'])
    P = {key(d): d for d in D if d['step'] == 12}; mov = {P[key(d)]['d'] for d in D if d['step'] == 15 and key(d) in P}; lo, hi = min(mov), max(mov)
    c = collections.Counter(); L = []
    for (s, d), x in a.items():
        if s != 12: continue
        y = b[s, d]; k = 'movable' if lo <= d <= hi else 'static' if hi < d or d < lo else ''; c[k, x['visible'] > 0, y['visible'] > 0] += 1
        if (x['visible'] > 0) != (y['visible'] > 0): L.append((d, k, x['raster'] if 'raster' in x else None, x['visible'], y['visible']))
    print('  block of the movable models %d..%d; (kind, > 0 with GREATER, > 0 with GEQUAL): draws' % (lo, hi), dict(c)); print('  zero only because of equal depth:', L[:60])
