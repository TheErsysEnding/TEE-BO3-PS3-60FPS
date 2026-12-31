"""more cases for part/mask.S: list of the pause menu (has testers), changed lists, switch, other target"""
from t_mask import *; import drawcmp, pm, cl2d
G0 = {int(k, 16): v for k, v in json.load(open('@BO3@/build/wf2/post/res/state2d.json')).items()}
m, c = machine('r20'); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); run_l = m.read(lst, 0x8000); f2 = pm.M('frame2', None); men = f2.rd(0x38c74200, 0x8000)
def parse(b):
    L = []; p = 0
    while b[p + 4]: L.append((p, b[p + 4], b[p + 5], struct.unpack_from('>I', b, p)[0])); p += L[-1][3]
    return L
def case(name, blob, sw=0, expect=None):
    S = {}
    for on in (False, True):
        m.reset(); patch(m, on); m.write(W, struct.pack('>8I', 0, sw, 0, 0, 0, 0, 0, 0)); m.write(lst, blob); p0 = m.r32(c + 8); r = m.call(0x3cfb80, vp); b = m.read(p0, m.r32(c + 8) - p0); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi); S[on] = (b, r.n, drawcmp.draws(m, b, G0, p0)[0], m.r32(W, 5), r.r3)
    same = S[False][0] == S[True][0]; t, ok = drawcmp.compare(S[False][2], S[True][2]); print('%-46s stream %s, instructions %d -> %d, work %s | %s' % (name, 'identical' if same else 'shorter by %d words' % ((len(S[False][0]) - len(S[True][0])) // 4), S[False][1], S[True][1], S[True][3], t)); assert expect == 'any' or (same if expect == 'same' else ok and not same); return S
def edit(b, f):
    b = bytearray(b)
    for i, (p, ty, fl, sz) in enumerate(parse(b)): f(b, i, p, ty)
    return bytes(b)
case('running game', run_l); case('pause menu (4 testers, level 2)', men, expect='same'); case('running game, switch = as the game', run_l, sw=1, expect='same')
case('pause menu, switch 2 (measuring)', men, sw=2, expect='any')
def no_test(b, i, p, ty):
    if ty == 23 and b[p + 18] and not b[p + 19] & 0x80: b[p + 18] = 0
case('pause menu without testers', edit(men, no_test))
last = [p for p, ty, fl, sz in parse(run_l) if ty == 23 and not fl & 0x80 and not run_l[p + 19] & 0x80]
for k in (0, len(last) // 2, len(last) - 1):
    b = bytearray(run_l); b[last[k] + 18] = 1; case('running game, element %d of %d asks level 1' % (k + 1, len(last)), bytes(b), expect='same')
fl = [p for p, ty, f, sz in parse(run_l) if ty == 23 and f & 0x80]; b = bytearray(run_l); b[fl[0] + 18] = 1; case('tester only in an extra picture (does not run here)', bytes(b))
# a mask as the last command: its constants would stay
P0 = [(p, sz) for p, ty, f, sz in parse(run_l) if ty == 23 and run_l[p + 19] & 0x80][0]; b = bytearray(run_l); b[last[-1] + 18] = 1; b[last[-1] + 19] |= 0x80; case('mask is the last command', bytes(b), expect='same')
# clear of depth and stencil together stays
pc = [p for p, ty, f, sz in parse(run_l) if ty == 5]; b = bytearray(run_l); b[pc[0] + 8] = 3; S = case('first clear also clears the depth', bytes(b)); print('   clears left:', [d[1] for d in S[True][2] if d[0] == 'CLEAR'])
# the same function for an extra picture (r4 = pointer to the number)
S = {}
for on in (False, True):
    m.reset(); patch(m, on); m.map(0x40300000, 0x1000) if not m.mapped(0x40300000) else None; m.w32(0x40300000, 6); p0 = m.r32(c + 8); r = m.call(0x3c695c, lst, 0x40300000); S[on] = m.read(p0, m.r32(c + 8) - p0); print('extra picture 6:', r, r.abi, len(S[on]) // 4, 'words', m.r32(W, 5))
print('extra picture: stream identical', S[False] == S[True]); m.close()
