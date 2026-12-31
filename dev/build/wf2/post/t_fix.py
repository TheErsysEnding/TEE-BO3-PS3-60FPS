"""test of part/fixp.S in the interpreter: programs of the chip's memory come from the recording frame1; the game's own functions draw the passes"""
import json, struct
from t_cube import *
from fx import *; import pbsets, pm
J = json.load(open(P + 'part_fixp.json')); at, wk = int(J['at'], 16), int(J['work'], 16); code = open(P + 'fixp.bin', 'rb').read(); f1 = pm.M('frame1', None); m.map(0xc31c0000, 0x50000); m.write(0xc31c7000, f1.rd(0xc31c7000, 0x38000)); m.map(wk & ~4095, 0x3000); m.write(wk, bytes(4096)); m.write(at, code)
L = {a: f1.rd(a, n) for a, n in ((pbsets.FZ, 320), (pbsets.CC, 448), (0xc31dcd00, 352), (pbsets.FX, 880))}; heads = (0x30643ac0, 0x30642630, 0x30642940, 0x3062e300); ref = m.read(0xc31c7000, 0x38000)
def show(t):
    for a, h in zip(L, heads): b = m.read(a, len(L[a])); print('   %-22s %x: %s, head %08x' % (t, a, 'original' if b == L[a] else 'ours, %d instructions' % len(words(b)[0]), m.r32(h)))
nm = {k: v for k, v in __import__('partlive').__dict__.items() if 0} if 0 else None
sym = {}
import subprocess
for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', P + 'fixp.elf'], capture_output=True, text=True).stdout.splitlines():
    x = l.split()
    if len(x) == 3: sym[x[2]] = int(x[0], 16)
def lists():
    p0 = m.r32(c + 8); r1 = m.call(0x3cdba8, vp, 2); p1 = m.r32(c + 8); r2 = m.call(0x3d5ae0, vp); p2 = m.r32(c + 8); assert not r1.abi and not r2.abi, (r1.abi, r2.abi); return m.read(p0, p1 - p0), m.read(p1, p2 - p1), r1.n, r2.n
lists(); A0 = lists(); m.reset(); m.write(0xc31c7000, f1.rd(0xc31c7000, 0x38000)); m.write(wk, bytes(4096)); m.write(at, code)
for x, o, n in J['parts']['fixp']['places']: x = int(x, 16); assert m.r32(x) == int(o, 16), (hex(x), hex(m.r32(x))); m.w32(x, 0x48000001 | (sym[n.split()[1]] - x) & 0x3fffffc)
B0 = lists(); show('after picture 1'); B1 = lists(); print('instructions original %d %d, first %d %d, second %d %d; work %s' % (A0[2:] + B0[2:] + B1[2:] + ([hex(x) for x in m.r32(wk, 6)],)))
for i in (0, 1):
    X, Y = cmds(A0[i]), cmds(B1[i]); d = [(x, y) for x, y in zip(X, Y) if x != y]; print(('depth copy', 'post-processing')[i], 'commands', len(X), len(Y), 'different:', [('%x' % x[0], ['%x' % q for q in x[1]], ['%x' % q for q in y[1]]) for x, y in d][:8])
b = m.read(pbsets.FX, 880); print('\n'.join(x for x in text(b) if 'MAD R' in x)); print('nothing else written in the area of the programs:', all(x == y or any(a - 0xc31c7000 <= i < a - 0xc31c7000 + len(L[a]) for a in L) for i, (x, y) in enumerate(zip(ref, m.read(0xc31c7000, 0x38000)))))
# another picture size: the constant 17 is set by the game from the target; here the numbers in the program must follow
m.hook(sym['fix_fx'], py=None, stop=True); r = m.call(0x3d5ae0, vp, check=False); print('at the draw: constant 17 =', m.rf(0x195b7f0 + 2048 + 272, 4), r.stop); m.unhook(sym['fix_fx'])
m.wf(0x195b7f0 + 2048 + 272, 768., 720., 1 / 768, 1 / 720); m.hook(0x3db9a8, ret=0); r = m.call(sym['fix_fx']); print('768x720:', [x for x in text(m.read(pbsets.FX, 880)) if 'MAD R' in x], r.abi); m.unhook(0x3db9a8)
m.w32(wk, 1); lists(); show('switch 1'); m.w32(wk, 0); lists(); show('switch 0'); m.close()
