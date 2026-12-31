"""the counterexample to the check of the figure position, in the machine code: a figure program with one more empty command (0) behind the program, loaded through the whole hook. Version 19 rewrites it (bones out of the constants), the converter does not know the block and leaves it.
Then somebody has to lower the limit of the command memory, because nobody has looked at the position. tailsim.py          = my part (ship/part_vpregen.json in version 19)          tailsim.py elf=zm_t30 = the finished build as it is"""
import sys, struct, json, subprocess; sys.path.insert(0, '@BO3@/src/ppc'); sys.stdout.reconfigure(encoding='utf8', errors='replace'); import ppcrun
D = '@BO3@/build/wf2/attack_vp/'; ELF = next((x[4:] for x in sys.argv if x.startswith('elf=')), None); ST = 0x2c90e40
if ELF: P = json.load(open('@BO3@/build/patch/%s.parts.json' % ELF))['parts']['vpregen_vpregen']; WK, hook, LIM = int(P['work'], 16), int(P['sym']['vp_hook2'], 16), 0x36fb00; m = ppcrun.Machine('@BO3@/build/patch/%s.elf' % ELF, snap='@BO3@/logs/snap/r20c')
else:
    J = json.load(open(D + 'ship/part_vpregen.json')); AT, WK, LIM = int(J['at'], 16), int(J['work'], 16), 0x379b00; m = ppcrun.Machine('@BO3@/build/bo3zm19s.elf', snap='@BO3@/logs/snap/r20c'); m.write(AT, open(D + 'ship/vpregen.bin', 'rb').read())
    hook = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', D + 'ship/vpregen.elf'], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}['vp_hook2']
m.hook(0x4094f0, ret=0, args=2, name='4094f0'); be = lambda w: struct.pack('>%dI' % len(w), *w); d = open(D + 'progs.bin', 'rb').read(); n, = struct.unpack_from('<I', d); k = 4; O = {}
for _ in range(n): a, nw = struct.unpack_from('<2I', d, k); O[a] = struct.unpack_from('<%dI' % nw, d, k + 8); k += 8 + 4 * nw
RUM = 0x2c9c000; assert not any(m.r32(RUM, 1024)); txl = lambda w: sum(1 for i in range(4, len(w) - 1, 1) if w[i] >> 22 & 31 == 25)
def groups(w):
    i = 3
    while w[i] & 0x3ffff == 0xb80: i += 1 + (w[i] >> 18)
    return i
figs = [a for a, w in O.items() if a % 16 == 0 and len(w) < 900 and w[3] & 0x3ffff == 0xb80 and txl(w) >= 15]; print(len(figs), 'figure programs'); bad = low = same = 0
for a in figs:
    for extra in (0, 1):
        w = list(O[a]); t = groups(w); w = w[:t + 4] + [0] * extra + w[t + 4:]; P0 = RUM + 0x100; m.write(RUM, bytes(0x100 + 4 * 1000)); m.write(RUM, be([0, P0, 0, 0])); m.write(P0, bytes([15]) + bytes(7) + struct.pack('>2H', 16, len(w)) + bytes(4) + be(w)); m.w32(WK, 0, 0, 0, 0); m.w32(ST, 0, 0, 0, 0); m.w32(0x1b7e508, LIM); m.w32(0x2552460, LIM); m.flush()
        r = m.call(hook, RUM + 8, RUM, limit=20000000); assert r.stop == 'ret' and not r.abi; st, wk, l = m.r32(ST, 4), m.r32(WK, 4), (m.r32(0x1b7e508), m.r32(0x2552460))
        if not extra: same += st[1] == 1 and l == (LIM, LIM)
        else: assert st[1] == 1 and wk[0] == 1, (st, wk); low += l == (LIM - 0x80,) * 2; bad += l == (LIM, LIM)
print('as they are: version 19 rewrites it and the limit stays normal: %d of %d' % (same, len(figs))); print('one more command behind the program: version 19 rewrites it, the converter leaves it; limit lowered %d, NOT lowered (figures with shortened lists although nobody knows the position) %d' % (low, bad))
