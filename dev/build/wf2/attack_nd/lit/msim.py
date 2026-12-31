"""msim.py: script builder for spu/jobsim.c and reader of its answers (own copy of the order agent's simlib, other folder)"""
import struct, subprocess, os, json, numpy as np
P32 = lambda *w: struct.pack('>%dI' % len(w), *[int(x) & 0xffffffff for x in w])
W = lambda p: p.replace('\\', '/').replace('C:/', '/mnt/c/')
class Script:
    def __init__(s): s.b = bytearray(); s.want = []
    def _k(s, c): s.b += b'\0' + P32(ord(c))
    def M(s, ea, d): s._k('M'); s.b += P32(ea, len(d)) + bytes(d)
    def Z(s): s._k('Z')
    def L(s, ls, d): s._k('L'); s.b += P32(ls, len(d)) + bytes(d)
    def R(s, r, *w): w = list(w) + [0] * (4 - len(w)); s._k('R'); s.b += P32(r, *w)
    def X(s, pc, tag=None, limit=0): s._k('X'); s.b += P32(pc, limit); s.want.append(('X', tag, 32))
    def D(s, ea, n, tag=None): s._k('D'); s.b += P32(ea, n); s.want.append(('D', tag, n))
    def d(s, ls, n, tag=None): s._k('d'); s.b += P32(ls, n); s.want.append(('d', tag, n))
    def r(s, k, tag=None): s._k('r'); s.b += P32(k); s.want.append(('r', tag, 16))
def run(prog, regs, s, name='t', env={}):
    H = '@BO3@/build/wf2/attack_nd/lit/spu/'; open(H + name + '.reg', 'w', newline='\n').write(''.join('%s %x %x %x\n' % (W(f) if f != '-' else '-', a, n, o) for f, a, n, o in regs)); open(H + name + '.scr', 'wb').write(s.b)
    if os.path.exists(H + name + '.out'): os.remove(H + name + '.out')
    e = ' '.join('%s=%s' % (k, v) for k, v in env.items())
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd %s && %s /tmp/and_%s %s.reg %s.scr %s.out' % (W(H), e, prog, name, name, name)], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    if not os.path.exists(H + name + '.out'): print(r.stdout[-3000:], r.stderr[-3000:], r.returncode); return [], r.stdout, r.returncode
    d = open(H + name + '.out', 'rb').read(); O = []; p = 0
    for k, t, n in s.want:
        if p + n > len(d): break
        x = d[p:p + n]; p += n; O.append((k, t, struct.unpack('>8I', x) if k == 'X' else x))
    return O, r.stdout[-6000:] + r.stderr[-2000:], r.returncode
