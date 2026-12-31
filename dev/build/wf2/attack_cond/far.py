"""far.py: part C with and without my repair, in the simulator (own copy simc: run B has another clear colour of the scene = 'whatever was in the memory').
Repair: the full screen triangle that the game draws anyway behind the depth pass at the far plane (step 13) writes 0 into the colour (mask on, blending 0 * new + 0 * old)."""
import subprocess, sys, os, glob, shutil, re, numpy as np
FAR = ['-set', '13:324=1010101', '-set', '13:310=1', '-set', '13:314=0', '-set', '13:318=0', '-set', '13:320=80068006']
def run(rec, *a, clear=None, out=None):
    e = ('CLEARB=%s ' % clear) if clear else ''; d = ''
    if out: shutil.rmtree('out/' + out, ignore_errors=True); os.makedirs('out/' + out); d = ' -dump 13,19,45 -o @BO3_WSL@/build/wf2/attack_cond/out/' + out
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_cond/simc && %s./rsxsim ../../../../logs/snap/%s/frame.cmd %s%s' % (e, rec, ' '.join(a), d)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace', env=dict(os.environ, MSYS_NO_PATHCONV='1')); return r.stdout + r.stderr
def pics(d): return {os.path.basename(f): np.fromfile(f, np.uint8) for f in sorted(glob.glob('out/%s/*B.raw' % d))}
if __name__ == '__main__':
    os.chdir('@BO3@/build/wf2/attack_cond')
    SKY = {'frame2': 570, 'frame3': 533}
    for rec in ('frame2', 'frame3'):
        for name, far in (('only the word (mem)', []), ('word + far triangle', FAR)):
            t = run(rec, '-two', *far, clear='3f5ac1e7'); L = [l for l in t.split('\n') if 'differ' in l or 'RESULT' in l]; print(rec, name, '|', len(L), 'lines;', (L[0][:150] if L else ''), '...', L[-1][:200] if L else t[-300:])
        # holes in the world: the sky and some big walls are missing in the light passes
        big = ['-skip', '15:%d' % SKY[rec], '-skip', '17:100-140', '-skip', '18:0-120']; both = ['-skip', '15:%d' % SKY[rec], '-skip', '12:900-1400', '-skip', '17:100-300', '-skip', '18:0-500', '-nocond']
        for name, sk in (('sky missing', ['-skip', '15:%d' % SKY[rec]]), ('sky and walls missing in both passes', None)):
            if sk is None:
                # the same walls out of the depth pass and the light passes: by address of their indices
                import walk
                T = walk.load(rec); k = lambda d: (tuple((d['st'].get(0x181c, 0) + 2 * x, n) for x, n in d['idx']), d['st'].get(0x1680)); Z = {k(d): d['d'] for d in T['draws'] if d['step'] == 12}; W = [d for d in T['draws'] if d['step'] in (17, 18) and k(d) in Z]; W = W[::7]; sk = ['-nocond', '-skip', '15:%d' % SKY[rec]]
                for st in (12, 17, 18):
                    q = sorted(Z[k(d)] if st == 12 else d['d'] for d in W if st == 12 or d['step'] == st)
                    for i in range(0, len(q), 60): sk += ['-skip', '%d:%s' % (st, ','.join(str(x) for x in q[i:i + 60]))]
            run(rec, *sk, out='h0'); P0 = pics('h0'); run(rec, *sk, clear='3f5ac1e7', out='h1'); P1 = pics('h1'); run(rec, *sk, *FAR, clear='3f5ac1e7', out='h2'); P2 = pics('h2')
            f = [x for x in P0 if '960x720_c' in x and x.startswith('s19')][0]; h = int((P0[f].reshape(-1, 4) == 0).all(1).sum())
            for x in P0:
                if x.startswith('s45') or x == f: a = lambda Q: int((P0[x].reshape(-1, 4) != Q[x].reshape(-1, 4)).any(1).sum()) if '_c' in x else int((P0[x] != Q[x]).sum()); d1, d2 = a(P1), a(P2); (d1 or d2 or x == f) and print('   ', rec, name, '(black pixels %d)' % h, x, 'different: only the word %d, word + far triangle %d' % (d1, d2))
    for d in ('h0', 'h1', 'h2'): shutil.rmtree('out/' + d, ignore_errors=True)
