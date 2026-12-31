import sys, pickle
for sn in ('fire', 'r20c'):
    SEG, sp = pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/out/hud_%s.pkl' % sn, 'rb'))
    for n, r, w in SEG:
        if n.startswith('HUD') or n == 'Draw2D':
            a = [x for x, y in w if sp - 0x40000 <= x < sp + 0x1000]; print(sn, n, 'lowest stack byte written: sp(16f408) - %x' % (sp - min(a)) if a else 'none')
