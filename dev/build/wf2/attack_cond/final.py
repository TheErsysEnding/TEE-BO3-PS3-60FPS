"""final.py: the picture with the repaired part A in the simulator: depth pass with GREATER OR EQUAL for the counted movable models, light pass without the draws whose counter is 0 then"""
import sys, json, subprocess, os, collections; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import walk
O = '@BO3@/build/wf2/attack_cond/out/'
def st(n): J = json.load(open(O + n + '.json')); return {(d['step'], d['draw']): d for d in (dict(zip(J['cols'], x)) for x in J['draws'])}
def rg(q):
    r = []
    for x in sorted(q):
        if r and r[-1][1] == x - 1: r[-1][1] = x
        else: r.append([x, x])
    return ['%d-%d' % tuple(x) for x in r]
def sim(rec, *o): return subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/sim/run.sh', '../../../logs/snap/%s/frame.cmd' % rec] + list(o), stdin=subprocess.DEVNULL, capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')).stdout
plain = lambda s, f: s.get(0xa6c) == f and s.get(0xa74) == 1 and not s.get(0x304) and not any(s.get(r) for r in (0xa60, 0xa64, 0xa68)) and s.get(0x183c) == 1 and s.get(0x1830) == 0x405
for rec in ('frame2', 'frame3'):
    T = walk.load(rec); D = T['draws']; key = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680), d['mat'])
    P = {key(d): d for d in D if d['step'] == 12}; ge = st(rec + '_ge'); lit = st(rec + '_n'); pr = [(P[key(d)], d) for d in D if d['step'] == 15 and key(d) in P]
    ok = [(a, b) for a, b in pr if sum(n for _, n in a['idx']) > 24 and plain(a['st'], 0x204) and plain(b['st'], 0x206)]; cnt = [a['d'] for a, b in ok]; skip = [b['d'] for a, b in ok if ge[12, a['d']]['visible'] == 0]
    o = []
    assert len(rg(cnt)) <= 256
    for r in rg(cnt): o += ['-set', '12:%s:a6c=206' % r]
    r = rg(skip)
    for i in range(0, len(r), 40): o += ['-skip', '15:%s' % ','.join(r[i:i + 40])]
    t = sim(rec, *o); print(rec, 'pairs', len(pr), 'plain and above 24 indices', len(ok), 'counter 0 with GEQUAL', len(skip), '|', [l for l in t.split('\n') if 'RESULT' in l])
    # the same with one draw more that is visible: the simulator must see it
    v = [b['d'] for a, b in ok if lit[15, b['d']]['final'] > 50][:1]; t = sim(rec, *(o + ['-skip', '15:%d' % v[0]])); print('   control, one visible draw left out as well:', [l for l in t.split('\n') if 'RESULT' in l])
