"""test of part/regs.S in the interpreter: the game's own function draws the post-processing; only the number of registers of the 4-tap passes may differ"""
import json, struct, subprocess
from t_cube import *
import pm
J = json.load(open(P + 'part_post2.json')); at, wk = int(J['at'], 16), int(J['work'], 16); code = open(P + 'regs.bin', 'rb').read(); m.write(wk, bytes(16)); sym = {}
for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', P + 'regs.elf'], capture_output=True, text=True).stdout.splitlines():
    x = l.split()
    if len(x) == 3: sym[x[2]] = int(x[0], 16)
def lists(): p0 = m.r32(c + 8); r = m.call(0x3d5ae0, vp); assert not r.abi, r.abi; return m.read(p0, m.r32(c + 8) - p0), r.n
lists(); A, na = lists(); m.write(at, code)
for x, o, n in J['parts']['regs']['places']: x = int(x, 16); assert m.r32(x) == int(o, 16), (hex(x), hex(m.r32(x))); m.w32(x, 0x48000001 | (sym[n.split()[1]] - x) & 0x3fffffc)
def show(t):
    B, nb = lists(); X, Y = cmds(A), cmds(B); d = [(x, y) for x, y in zip(X, Y) if x != y]; print('%-34s commands %d %d, instructions %d %d, different:' % (t, len(X), len(Y), na, nb), [('%x' % x[0], ['%x' % q for q in x[1]], ['%x' % q for q in y[1]]) for x, y in d], 'head', hex(m.r32(0x30641450)))
show('first picture (ours: 16)')
for v in (2, 4, 8, 32, 0): m.w32(wk, v); show('4-tap: word %d' % v)
m.w32(wk + 4, 6); show('blur: word 6'); m.w32(wk + 4, 2); show('blur: 2 = the game'); m.w32(wk, 2); show('4-tap: 2 = the game'); m.w32(wk, 0); m.w32(0x30641450, 0x0f050300); show('other head word'); m.close()
