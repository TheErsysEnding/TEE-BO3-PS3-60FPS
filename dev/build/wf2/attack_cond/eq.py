"""eq.py: light passes with EQUAL instead of GEQUAL for the draws that have a partner in the depth pass: every visible pixel must have exactly the depth of the depth pass
(= the positions of both vertex programs are the same bit for bit). Draws without a partner keep GEQUAL."""
import sys, json, subprocess, os, collections; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import walk
O = '@BO3@/build/wf2/attack_cond/out/'
def st(n): J = json.load(open(O + n + '.json')); return {(d['step'], d['draw']): d for d in (dict(zip(J['cols'], x)) for x in J['draws'])}
for rec in sys.argv[1:] or ['frame2', 'frame3']:
    T = walk.load(rec); D = T['draws']; key = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680), d['mat'])
    P = {key(d) for d in D if d['step'] == 12}; opt = []; n = 0
    for s in (15, 16, 17, 18, 19):
        q = sorted(d['d'] for d in D if d['step'] == s and key(d) not in P); r = []; opt += ['-set', '%d:a6c=202' % s]; n += 1      # the whole step with EQUAL
        for x in q:
            if r and r[-1][1] == x - 1: r[-1][1] = x
            else: r.append([x, x])
        for x in r: opt += ['-set', '%d:%d-%d:a6c=206' % (s, x[0], x[1])]; n += 1                                                 # the draws without a partner as before
        print(rec, 'step', s, 'pairs', sum(1 for d in D if d['step'] == s) - len(q), 'of', sum(1 for d in D if d['step'] == s))
    assert n <= 256, n
    r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/sim/run.sh', '../../../logs/snap/%s/frame.cmd' % rec] + opt + ['-stat', '@BO3_WSL@/build/wf2/attack_cond/out/%s_n' % rec, '-statb', '@BO3_WSL@/build/wf2/attack_cond/out/%s_eq' % rec], stdin=subprocess.DEVNULL, capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    print('\n'.join(l for l in r.stdout.split('\n') if 'RESULT' in l or 'differ' in l)[:1500]); a, b = st(rec + '_n'), st(rec + '_eq')
    for s in (15, 16, 17, 18, 19):
        z = [(k[1], a[k]['visible'], b[k]['visible']) for k in a if k[0] == s and a[k]['visible'] != b[k]['visible']]; print('   step', s, 'draws whose number of visible pixels changes with EQUAL:', len(z), z[:12])
