"""which bytes of the program heads change the commands: every byte of each head changed, the command lists compared"""
import sys, struct; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/attack_post', '@BO3@/src/ppc']
import t_cube as T
H = {'fz': 0x30643ac0, 'cc': 0x30642630, 'cn': 0x30642940, 'fx': 0x3062e300}; m = T.machine(); m.option('tb', T.TB); RING = {0x1680, 0x16a0, 0x181c}
def go(which):
    m.w32(m.c + 8, 0x30100000)
    m.call(0x3cdba8, m.vp, 2) if which == 'fz' else m.call(0x3d5ae0, m.vp)
    p1 = m.r32(m.c + 8); return [(h, d if h & 0xfffc not in RING else ()) for h, d in T.cmds(m.read(0x30100000, p1 - 0x30100000))]
glow = m.r32(0x19756f0) if 0 else None
for k, h in H.items():
    if k == 'cn': continue
    ref = go(k); ref = go(k); o = m.read(h, 16); R = {}
    for i in range(16):
        for v in (0x01, 0x10, 0x5a, 0xff):
            b = bytearray(o); b[i] ^= v; m.write(h, bytes(b))
            try: x = go(k)
            except Exception as e: R.setdefault(i, []).append('stop %02x' % v); continue
            if x != ref: d = [('%x' % (a[0] & 0xfffc)) for a, c in zip(x, ref) if a != c][:3]; R.setdefault(i, []).append('%02x:%s' % (v, ','.join(d)))
        m.write(h, o); go(k)
    print(k, o.hex(), 'bytes with an effect:', R)
m.close()
