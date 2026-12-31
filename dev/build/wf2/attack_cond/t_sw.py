"""t_sw.py: the switch of mask2.S as it stands in live_cd.json (0 = decide, 1 = as the game, 2 = always leave out) on the 2D list of the snapshots (pause menu open): number of draws, clears, counters"""
import dis, inspect
import sys; sys.argv = ['x']; src = open('@BO3@/build/wf2/attack_cond/t_fin.py', encoding='utf8').read().split('t_d2.patch = patch')[0].replace("FN = sys.argv[1:]", "FN = ['live_cd.json']"); exec(src)
for sn in ('r20', 'fire'):
    m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc)
    for v, sw in (('game', 0), ('part', 0), ('part', 1), ('part', 2)):
        m.reset(); patch(m, v, sw); b, r, p0 = go(m, c, 0x3cfb80, vp); R = drawcmp.draws(m, t_d2.flat(m, b), G0)[0]; print(sn, v, 'switch', sw, 'draws', sum(d[0] == 'DRAW' for d in R), 'clears', sum(d[0] == 'CLEAR' for d in R), 'work', m.r32(WK['mask'], 5), 'instructions', r.n)
    m.close()
