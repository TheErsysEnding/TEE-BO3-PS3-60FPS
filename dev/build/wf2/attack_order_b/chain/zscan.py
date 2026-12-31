"""zscan.py rec [from to]: every command that touches the coarse depth memory (zcull), depth/stencil state, targets, in the order of the picture, with step and draw number.
Equal lines are joined; for the depth and stencil state only changes in front of a draw are shown."""
import sys, struct, collections
sys.path.insert(0, '@BO3@/build/wf2/shadow'); import sm
rec = sys.argv[1]; A = int(sys.argv[2]) if len(sys.argv) > 2 else 0; B = int(sys.argv[3]) if len(sys.argv) > 3 else 99
m = sm.M(rec); best = None
for h in sm.frame_start(m):
    n = sum(1 for x in sm.walk(m, h))
    if best is None or n > best[0]: best = (n, h)
base, slot, ng = m.h[14], m.h[15], len(sm.NAMES)
WATCH = {0x1ea4: 'ZC_CTL0', 0x1ea8: 'ZC_CTL1', 0x1eac: 'SCULL', 0x1d84: 'ZC_EN', 0x1438: 'ZC_CLEAR', 0x234: 'ZC_INVAL', 0x1d8c: 'CLEAR_Z', 0x1d90: 'CLEAR_COL', 0x1d94: 'CLEAR', 0x208: 'FORMAT', 0x220: 'TARGET', 0x210: 'COL0', 0x214: 'DEPTH_OFF', 0x22c: 'ZPITCH', 0x20c: 'PITCH', 0x1d88: 'WINOFF', 0x1820+0xffff: ''}
STATE = {0xa6c: 'ZFUNC', 0xa70: 'ZWR', 0xa74: 'ZTEST', 0x328: 'ST', 0x330: 'STF', 0x334: 'STREF', 0x338: 'STMASK', 0x32c: 'STWM', 0x33c: 'SFAIL', 0x340: 'ZFAIL', 0x344: 'ZPASS', 0x324: 'CMASK', 0x304: 'AT', 0x1d60: 'FPC', 0x394: 'DMIN', 0x398: 'DMAX', 0xa1c: 'CLIPMIN', 0xa20: 'CLIPMAX', 0xa28: '', 0x1d7c: 'AA', 0x380: 'DBOUND', 0x384: 'DB0', 0x388: 'DB1', 0x1ff8: 'x', 0x304: 'AT', 0x308: 'ATF', 0x30c: 'ATR', 0x8c0: 'SCX', 0x8c4: 'SCY', 0xa60: 'PO_P', 0xa64: 'PO_L', 0xa68: 'PO_F', 0xa78: 'POF', 0xa7c: 'POB', 0x184c: 'x'}
st = []; G = {}; last = {}; cnt = collections.Counter(); out = []; nd = collections.Counter(); run = None
def flush():
    global run
    if run: print('   step %3s draws %5d..%-5d %s' % run); run = None
for a, me, V in sm.walk(m, best[1]):
    if isinstance(me, str): break
    if me == 0x20001: continue
    ni = me >> 16; me &= 0xffff
    if me == 0x1800:
        k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
        if 0 <= k < 2 * ng:
            if k & 1:
                if st and st[-1] == k >> 1: st.pop()
                if k in (1, 3): break
            else: st.append(k >> 1)
        continue
    if me == 0x1efc: continue
    s = st[-1] if st else -1
    for i, v in enumerate(V):
        x = me if ni else me + 4 * i
        if x in WATCH:
            G[x] = v
            if A <= s <= B or s < 0:
                flush(); print('%08x step %3s draw %5d  %-9s %08x' % (a, s, nd[s], WATCH[x], v))
        elif x == 0x1808:
            if v:
                if A <= s <= B:
                    t = ' '.join('%s=%x' % (STATE[q], G.get(q, 0)) for q in STATE if STATE[q] not in ('', 'x') and q in G and G[q] != last.get(q))
                    if t: flush(); print('   step %3s draw %5d   %s' % (s, nd[s], t)); last.update(G)
                nd[s] += 1
        else: G[x] = v
