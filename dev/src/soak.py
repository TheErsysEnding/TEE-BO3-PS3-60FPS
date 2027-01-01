"""soak.py minutes [name]: long run in a match that is in round 20 (zkill.py / autorun.round20 before): fixed crowd, walking, turning, shooting with different weapons, grenades, reloading, pause menu.
After every block: is the game alive (level time goes on), health, pictures per second, free memory; every 10 minutes a picture. Log: logs/soak_<name>.log.   Stops at the first dead answer (exit 3), the game is then left as it is for hang.py"""
import sys, re, time; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
from remote import send, picture; from ps3 import *; import hold, give, crowd
MIN = float(A[0]) if A else 60; NAME = A[1] if len(A) > 1 else 'v20'; LOG = open('@BO3@/logs/soak_%s.log' % NAME, 'a', encoding='utf8', newline='\n')
def say(*a): t = time.strftime('%T ') + ' '.join(str(x) for x in a); print(t, flush=True); LOG.write(t + '\n'); LOG.flush()
GUNS = ['minigun', 'ar_standard', 'pistol_standard', 'smg_fastfire', 'ray_gun', 'shotgun_pump', 'lmg_light', 'minigun', 'ar_marksman', 'sniper_fastbolt', 'smg_standard', 'ray_gun']
WALK = 'pad 1800 0 128 0; pad 1800 0 128 255; pad 1500 0 0 128 160 128; pad 1500 0 255 128 100 128; pad 2500 0 128 128 200 128; '
f = ftp(); t0 = time.time(); n = 0; last = 0; pic = 0; F = []
while time.time() - t0 < MIN * 60:
    w = GUNS[n % len(GUNS)]; g = give.load(f, w); place = 'tp 857 -5331 128 0 0' if n % 3 else 'tp 1400 -5335 128 0 0'
    c = 'w32 %x 1f4; %s; wait 6000; scall %x; wait 1200; mark a; ' % (crowd.total(), place, g)
    c += hold.cmd(f, 0x800) + '; ' + WALK + hold.cmd(f, 0) + '; mark b; pad 200 0080; wait 1500; pad 300 0200; wait 1800; pad 150 0008; wait 2500; pad 150 0008; wait 1500; mark c; %s; pad 6000 0 128 128 170 128; mark d; sys 352 2c9fc00; r32 2c9fc00 2; where' % place      # square = reload, r1 / grenade, pause menu and back
    a = send(f, c, 75, 34); M = {x[1]: (int(x[2]), int(x[3])) for x in re.finditer(r'mark ([abcd]) n=(\d+) t=(\d+)', a)}; h = re.search(r'health (\S+) leveltime (\d+)', a); m = re.search(r'^02c9fc00: (\S+) (\S+)', a, re.M); r = re.search(r'call -> (\S+)', a)
    if a.startswith('KEINE ANTWORT') or not h or len(M) < 4:
        time.sleep(15); a = send(f, 'where', 20, 3); h = re.search(r'health (\S+) leveltime (\d+)', a)
        if a.startswith('KEINE ANTWORT') or not h: say('TOT nach %.1f min, Runde %d, Waffe %s' % ((time.time() - t0) / 60, n, w)); sys.exit(3)
        say('Antwort unvollstaendig, Spiel lebt'); n += 1; continue
    lt = int(h[2]); fps = lambda x, y: 1000. * (M[y][0] - M[x][0]) / max(M[y][1] - M[x][1], 1); F.append((fps('a', 'b'), fps('c', 'd')))
    say('%5.1f min  Runde %3d  %-16s %s  Feuer+Laufen %.1f FPS, Umsehen %.1f FPS  health %s  Levelzeit %d%s  frei %s KB' % ((time.time() - t0) / 60, n, w, 'da ' if r and int(r[1], 16) else 'fehlt', *F[-1], h[1], lt, '' if lt > last else ' STEHT', int(m[2], 16) // 1024 if m else '?')); last = lt; n += 1
    if h[1].startswith('0000'): say('Spielfigur tot'); sys.exit(2)
    if time.time() - t0 > pic * 600: send(f, 'shot', 20, 3); time.sleep(2); picture(f, 'soak_%s_%02d' % (NAME, pic)); pic += 1
say('ENDE nach %.1f min, %d Runden, Mittel Feuer+Laufen %.1f, Umsehen %.1f FPS' % ((time.time() - t0) / 60, n, sum(x for x, _ in F) / len(F), sum(y for _, y in F) / len(F))); f.quit()
