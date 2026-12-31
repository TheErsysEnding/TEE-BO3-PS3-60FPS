"""dry run of texpic.py on the PC with a made up console (nothing is contacted: the modules ps3 and remote are replaced before texpic.py imports them).  texpic_dry.py LIMIT [wrong] [same]"""
import sys, types, re, numpy as np
A = sys.argv[1:]; S = {'lim': int(A[0], 16), 'n': 0., 't': 0, 'pic': None}; rng = np.random.default_rng(1); base = rng.integers(0, 256, (720, 1024, 4)); LOG = []
class F:
    def quit(s): LOG.append('quit')
def send(f, t, *a):
    LOG.append(t); r = ''; body = t; m = re.match(r'repeat (\d+); (.*); next(.*)', t)
    if m: body = '; '.join([m[2]] * int(m[1])) + m[3]
    for c in body.split('; '):
        q = c.split(); low = S['lim'] & 0x80
        if q[0] == 'w32' and q[1] == '1b7e508': S['lim'] = int(q[2], 16)
        if q[0] == 'r32': r += '%08x: %08x\n' % (int(q[1], 16), S['lim'])
        if q[0] == 'wait': S['t'] += int(q[1]); S['n'] += int(q[1]) / (24.5 if low and 'same' not in A else 20)
        if q[0] == 'mark': r += 'mark %s n=%d t=%d\n' % (q[1], S['n'], S['t'])
        if q[0] == 'snap':
            im = base + rng.integers(0, 3, base.shape) * (rng.random(base.shape) < .001)
            if 'wrong' in A and low: im[300:360, 600:700] = 0
            S['pic'] = im.clip(0, 255).astype(np.uint8).tobytes(); r += 'snap ok\n'
    return r + 'done 1\n'
p = types.ModuleType('ps3'); p.ftp = F; p.T = '/x/'; p.get = lambda f, n: bytes(64) + S['pic']; sys.modules['ps3'] = p; q = types.ModuleType('remote'); q.send = send; sys.modules['remote'] = q
import time; time.sleep = lambda s: None; src = open('@BO3@/build/wf2/attack_vp/texpic.py', encoding='utf8').read().replace('check/texpic.npz', 'check/texpic_dry.npz')
try: exec(compile(src, 'texpic.py', 'exec'), {'__name__': '__main__'})
except AssertionError as e: print('stopped:', e)
assert S['lim'] == int(A[0], 16), 'limit not put back'
