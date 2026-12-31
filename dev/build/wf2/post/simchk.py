"""simchk.py [set of pbsets ...]: calculates every variant program in my copy of the simulator beside the original: depth copy (step 23) and edge smoothing (from the recorded 9c0000), colour correction from the calculated scene.
Prints how many pixels differ. All runs in one WSL call"""
import sys, os, subprocess, re; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; ARG = sys.argv[1:]; sys.argv = ['x']
from fx import *; import pbsets, numpy as np
H = '@BO3@/build/wf2/post/sim/'; os.makedirs(H + 'p', exist_ok=True)
def scene():
    """the scene before the post-processing (calculated by the simulator) in the layout of the memory"""
    f = H + 'scene_f80000.raw'
    if not os.path.exists(f): a = np.fromfile(H + 'd1/s41_00f80000_960x720_cA.raw', np.uint32).reshape(720, 960); b = np.zeros((720, 1024), np.uint32); b[:, :960] = a; b.tofile(f)
    return 'scene_f80000.raw'
def run(jobs):
    """jobs = [(name, place, bytes, control or None)] -> {name: text}"""
    F = '../../../../logs/snap/frame1/frame.cmd'; sc = scene(); L = ['#!/bin/sh', 'cd @BO3_WSL@/build/wf2/post/sim']; K = {pbsets.FZ: '-steps 23', pbsets.CC: '-steps 45 -skip 45:13-14 -both -mem c0f80000=%s' % sc, pbsets.FX: '-steps 45 -skip 45:0-12,14 -both'}
    for i, (n, a, b, ct) in enumerate(jobs):
        b = b[:words(b)[1]]; open(H + 'p/%d.fp' % i, 'wb').write(b); L.append('echo "@@%d"; ./rsxsim %s -t 8 %s -fp %x=p/%d.fp%s 2>&1 | grep -a "differ\\|RESULT\\|unknown"' % (i, F, K[a], fnv(pbsets.orig(a, pbsets.LEN[a])), i, ',%x' % ct if ct else ''))
    open(H + 'p/run.sh', 'w', newline='\n').write('\n'.join(L) + '\n'); r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/post/sim/p/run.sh'], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'), encoding='utf8', errors='replace').stdout
    return {jobs[int(p.split('\n', 1)[0])][0]: p.split('\n', 1)[1].strip() for p in r.split('@@')[1:]}
if __name__ == '__main__':
    J = []; N = {pbsets.FZ: 'depth copy', pbsets.CC: 'colour corr', pbsets.FX: 'edge smooth'}; seen = set()
    for s in ARG or ['all1']:
        for n, w in pbsets.SETS[s]():
            for a, d in w:
                if a in N and d not in seen: seen.add(d); J.append(('%s | %s' % (N[a], n), a, d, None))
    R = run(J)
    for n, a, d, c in J: print(n) if 0 else print(n + "   -> " + R.get(n, "?").split("\n")[0][36:180]); 0 and print('    ' + '\n    '.join(x[:200] for x in R.get(n, 'no answer').split('\n')))
