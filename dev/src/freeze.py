"""freeze.py [scene] [fire | fire=4.5] | off : freezes the running match in the pause menu at one of the fixed places (scenes as in stepts.py / framedump.py); fire = while the Death Machine shoots into the horde.
fire=4.5: again and again (at most 8 times) until the step of the effects (36) takes at least 4.5 ms, so that the moment is a hard one.
The picture then stands still until 'freeze.py off', so several tools can measure the same picture (stepts.py ... now stay, fpx.py take 0, picab ...)."""
import sys; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
from remote import send; from ps3 import ftp; import crowd
SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180), (1400, -5335, 0), (1400, -5335, 90), (857, -5331, 45), (1400, -5335, 270)]; f = ftp()
try:
    if 'off' in A: print(send(f, 'gpu 0; clip 0 0 0; pad 150 0008; wait 900; where', 15, 1.5).strip()[-160:])
    else:
        low = ([float(a[5:]) for a in A if a.startswith('fire=')] or [0])[0]; fire = 'fire' in A or low > 0; A = [a for a in A if not a.startswith('fire')]; x, y, yaw = SC[int(A[0]) if A else 0]
        def go():
            if fire: send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait %d; scall %x; wait 900; tp %d %d 128 0 %d; %s; wait %d; pad 150 0008; wait 1500; %s' % (crowd.total(), x, y, yaw, 15000 if low else 9000, g, x, y, yaw, hold.cmd(f, 0x800), 1500 + 230 * (n % 4), hold.cmd(f, 0)), 45, 1.5, 20 if low else 14)
            else: send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6)
        n = 0
        if fire: import give, hold; g = give.load(f, 'minigun')
        go()
        while low:                                        # is the moment hard enough? step 36 by the chip's own time stamps
            import re; sys.path.insert(0, '@BO3@/build/wf2/mem'); import stepts; o = []; stepts.run(send, f, 0, 1, [('x', 'wait 1')], True, True, o.append); m = [float(re.search(r'EMISSIVE_FX +([0-9.]+)', t)[1]) for t in o if 'EMISSIVE_FX' in t]; print('Versuch %d: Effekte %.2f ms' % (n + 1, m[0] if m else -1), flush=True); n += 1
            if m and m[0] >= low or n >= 8: break
            send(f, 'gpu 0; pad 150 0008; wait 1500', 15, 1.5); go()
        print(send(f, 'gpu 1; wait 400; where', 12, 1.5).strip()[-200:])
finally: f.quit()
