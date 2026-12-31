"""the numbers of the picture size come from the target of THIS draw: the entry of the target table that the edge smoothing uses gets another size, everything else stays"""
import sys, struct; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0]
import t_fix as F
t = F.T(); m = t.m; S = 0x195b7f0; o1, o2 = struct.unpack('>2H', m.read(F.SYM['fix_tab'] + 192 + 56, 4)); num = lambda o: struct.unpack('>4f', b''.join(struct.pack('>I', F.chk.SW(x)) for x in struct.unpack('>4I', t.place('fx')[o:o + 16])))
log = []
def see(mm): log.append((mm.r32(S + 7300), mm.r32(S + 7304), [round(x, 6) for x in struct.unpack('>4f', mm.read(S + 0, 16))][:0])); return None
t.pic(); print('normal: size in the state %dx%d, numbers' % tuple(m.r32(S + 7300, 2)), num(o1), num(o2))
for k in range(80):
    e = m.r32(0x1b8db80 + 32 * k, 8)
    if 960 in e[2:6] or 1280 in e[2:6]: print('   target %d: %s' % (k, ['%x' % x for x in e])) if k < 0 else None
idx = None
def hk(mm): global idx; idx = mm.r.gpr[5] & 255 if hasattr(mm, 'r') else None
# which target: the byte that the function hands over (3d5cb8 / 1953(r29)); r29 is found from the call: try every entry with 960x720 and see which one moves the numbers
E = [k for k in range(80) if struct.unpack('>4H', m.read(0x1b8db80 + 32 * k + 8, 8)) and (960 in m.r32(0x1b8db80 + 32 * k, 8) and 720 in m.r32(0x1b8db80 + 32 * k, 8) or b'\x03\xc0\x02\xd0' in m.read(0x1b8db80 + 32 * k, 32))]
print('targets with 960x720:', E)
for k in E:
    a = 0x1b8db80 + 32 * k; old = m.read(a, 32); new = old.replace(b'\x03\xc0\x02\xd0', b'\x05\x00\x02\x58').replace(struct.pack('>I', 960), struct.pack('>I', 1280)).replace(struct.pack('>I', 720), struct.pack('>I', 600)); m.write(a, new)
    try: t.pic(); n = num(o1); print('   target %2d with 1280x600: picture of the smoothing = %.0f x %.0f, state at the end %dx%d' % (k, .33 / n[0], .33 / n[1], *m.r32(S + 7300, 2)))
    except AssertionError as e: print('   target %2d:' % k, 'commands jump', str(e)[:80])
    m.write(a, old)
m.close()
# the same draw: what does the corner program get as constant 17 (the game's own way to the same numbers)?
t = F.T(); m = t.m; a = 0x1b8db80 + 32 * 37; old = m.read(a, 32); new = old.replace(b'\x03\xc0\x02\xd0', b'\x05\x00\x02\x58').replace(struct.pack('>I', 960), struct.pack('>I', 1280)).replace(struct.pack('>I', 720), struct.pack('>I', 600)); m.write(a, new); A, B = t.pic(); c17 = None; prog = None; L = []
for h, v in B:
    r = h & 0xfffc
    if r == 0x1efc:
        n = v[0]
        for k in range((len(v) - 1) // 4):
            if n + k in (17, 273, 256 + 17): c17 = struct.unpack('>4f', struct.pack('>4I', *v[1 + 4 * k:5 + 4 * k]))
    if 0x1f00 <= r < 0x1f00 and 0: pass
    if r == 0x8e4: prog = v[0] & ~3
    if r == 0x1808 and v[0]: L.append((prog, c17))
D = []; prog = None
for h, v in B:
    r = h & 0xfffc
    if r == 0x8e4: prog = v[0] & ~3
    if r == 0x1efc:
        for k in range((len(v) - 1) // 4):
            c = struct.unpack('>4f', struct.pack('>4I', *v[1 + 4 * k:5 + 4 * k]))
            if c[0] in (960., 1280.) or abs(c[0] - 1 / 1280) < 1e-9 or abs(c[2] - 1 / 1280) < 1e-9: D.append((v[0] + k, c))
    if r == 0x1808 and v[0] and prog is not None and (prog & 0xfffffff) == 0x31c7840: print('draw of the smoothing: size constants so far', D[-3:])
n = num(o1); print('numbers in the program', n[:2], num(o2)[:2], '= 0.33 / size, 2 / size of', .33 / n[0], .33 / n[1]); m.close()
