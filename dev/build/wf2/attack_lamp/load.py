"""load.py: does every program load of a recorded picture set the load pointer (1e9c) itself, right in front of its words?  (then a list that leaves another pointer behind cannot disturb what follows)
Also: is any slot 508..511 read by a program of the game, and what are the last values of the registers that the common draw of the sun maps writes (1680, 1740, 1714, 1ea0) in front of the first later draw."""
from state4 import *
for rec in sys.argv[1:] or ('frame1', 'frame2', 'frame3'):
    m = M(rec); best = max(frame_start(m), key=lambda s: sum(1 for x in ev(m, s))); ok = bad = 0; last = None; ptr = False; hi = 0; A = St(); seen = 0
    for a, me, V in ev(m, best):
        if me == 'j': continue
        q = me & 0xffff
        if q == 0x1e9c: ptr = True
        elif q == 0xb80:
            if ptr: ok += 1
            else: bad += 1; print('  load without its own pointer at %x' % a)
        elif q != 0xb80 and last == 0xb80: ptr = False                    # another command: the next load must set it again
        last = q; A.do(me, V)
        if q == 0xb80 and A.ld > 4 * 508: hi += 1
        if q == 0x1808 and V[0]:
            seen += 1
    print('%s: %d blocks of program words with their own pointer in front, %d without; blocks that reach slot 508 or more: %d; %d draws' % (rec, ok, bad, hi, seen))
    m = None
