"""msim.py: own runner of the translated job programs (same script format as order/simlib.py), all files stay in attack_order_b/sim"""
import sys, os, struct, subprocess, json
O_ = '@BO3@/build/wf2/order'
if O_ not in sys.path: sys.path.insert(0, O_)
import simlib
from simlib import Script, P32, regions
W = lambda p: p.replace('\\', '/').replace('C:/', '/mnt/c/')
H = '@BO3@/build/wf2/attack_order_b/sim/'
def run(prog, regs, s, name='t', env={}, exe=None):
    open(H + name + '.reg', 'w', newline='\n').write(''.join('%s %x %x %x\n' % (W(f) if f != '-' else '-', a, n, o) for f, a, n, o in regs)); open(H + name + '.scr', 'wb').write(s.b)
    e = ' '.join('%s=%s' % (k, v) for k, v in env.items()); exe = exe or '/tmp/order_' + prog
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd %s && %s %s %s.reg %s.scr %s.out' % (W(H), e, exe, name, name, name)], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    d = open(H + name + '.out', 'rb').read(); os.remove(H + name + '.scr'); os.remove(H + name + '.out'); O = []; p = 0
    for k, t, n in s.want:
        if p + n > len(d): break
        x = d[p:p + n]; p += n; O.append((k, t, struct.unpack('>8I', x) if k == 'X' else x))
    return O, r.stdout[-6000:] + r.stderr[-2000:], r.returncode
