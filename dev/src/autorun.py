"""One complete run without anybody at the console: start from the disc icon, local match, phases, quit.
autorun.py name phases rounds [zombies 0/1]  |  autorun.py start [zombies 0/1]  |  autorun.py quit
     autorun.py clock [500|700]  |  autorun.py r20 name phases rounds 700[,500]   (round 20 with all zombies)
     autorun.py hold 700|500   (into round 20, the game keeps running there)
     The XMB cursor must be on the disc icon (it stays there after quitting)."""
import sys, time, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import *; from remote import send, picture; import phases, numpy as np; from PIL import Image
S = '@BO3@/logs/shots/'; say = lambda *a: print(time.strftime('%T'), *a)
def like(a, b, box):
    x, y = [np.asarray(Image.open(S + n).convert('L').crop(box), float).ravel() for n in (a, b)]; return float(np.corrcoef(x, y)[0, 1])
def stop(why): say('ABBRUCH:', why); web('/xmb.ps3$exit'); sys.exit(1)
def start(zom=True):
    """from the XMB (cursor on the disc icon) into a running local match with an invulnerable player on the fixed spot"""
    if '(XMB)' not in state(): say('nicht im XMB, nichts gemacht'); sys.exit(1)
    time.sleep(12)                                        # on 2026-12-30 the XMB froze when the screenshot came right after an upload: give webMAN time
    xmbshot('auto_xmb'); c = like('auto_xmb.png', 'xmb_start.png', (205, 205, 365, 300)); say('Disc-Symbol passt zu %.2f' % c)
    if c < .9: say('Auswahl steht nicht auf BO3, nichts gemacht'); sys.exit(1)
    time.sleep(4)
    for k in range(2):                                    # once in a while the XMB does not take the button press
        web('/pad.ps3?cross'); time.sleep(2); web('/pad.ps3?off'); time.sleep(17)
        if '(XMB)' not in state(): break
        say('noch im XMB', xmbshot('auto_fehl'))
        if like('auto_fehl.png', 'xmb_start.png', (205, 205, 365, 300)) < .9: break      # something else on the screen: do not press again
    if '(XMB)' in state(): say('Spiel startet nicht', xmbshot('auto_fehl')); sys.exit(1)
    f = ftp(); say('Titel', send(f, 'take 1; wait 500; pad 200 4000; wait 24000; shot', 50).strip()[-30:]); time.sleep(2); picture(f, 'auto_menue')
    c = like('auto_menue.png', 'hd2.png', (28, 105, 145, 232)); say('Menue "Lokal" passt zu %.2f' % c)
    if c < .4:                                            # after a reboot the title screen comes later: the button press was too early
        say('noch einmal', send(f, 'pad 200 4000; wait 24000; shot', 50).strip()[-30:]); time.sleep(2); picture(f, 'auto_menue')
        c = like('auto_menue.png', 'hd2.png', (28, 105, 145, 232)); say('Menue "Lokal" passt zu %.2f' % c)
    if c < .4: f.quit(); stop('Menue sieht anders aus als erwartet')
    say('Runde', send(f, 'pad 150 4000; wait 4500; pad 150 4000; wait 42000; where', 65).strip()[-60:]); time.sleep(1)
    a = send(f, 'pad 1500 4000; wait 5000; god 1; dvar 2c38ae0 1; dvar 19083c4 %d; %s; wait 1000; where' % (not zom, phases.HOME), 30); say(a.strip()[-190:])
    if a.startswith('KEINE ANTWORT'): f.quit(); say('das Spiel antwortet nicht mehr: hang.py zeigt, wo es steht'); sys.exit(2)      # the text behind it is an old answer
    if 'client 018c42e8' not in a: f.quit(); stop('keine Spielfigur')
    f.quit()
CLOCKS = {'500': (500, 650), '700': (700, 850)}          # TEE allowed exactly these two on this console, nothing higher
def clock(k=None):
    """reads the clock or switches it. TEE: the XMB stays at 500/650, 700/850 only inside the game. webMAN sets its own game clock
    when a game starts and does not go back afterwards (its XMB value 0 means: leave it), so leave() does that."""
    if k:
        g, v = CLOCKS[k]
        if k != '500' and '(XMB)' in state(): say('im XMB nur 500/650, nichts gemacht'); sys.exit(1)
        if clock() == (g, v, v): return g, v, v                # already there
        time.sleep(6); web('/gpuclock.ps3?%d|%d|%d' % (g, v, v), 40); time.sleep(4)     # never right after another step
    m = re.search(r'GPU: (\d+) Mhz \| VRAM: (\d+)/(\d+)', web('/gpuclock.ps3')[1]); r = tuple(int(x) for x in m.groups()) if m else None
    if k and r != (g, v, v): say('Takt passt nicht:', r); sys.exit(1)
    return r
def round20(nr=20):
    """in a match without zombies: ends round 1 by the script variables, so that round nr begins, then lets the zombies in"""
    import gscvar; gscvar.dump('auto'); V = gscvar.Vars('auto'); v = {n: [x for x in V.named(n) if x['type'] == 7] for n in ('round_number', 'zombie_total')}
    if any(len(x) != 1 for x in v.values()) or v['round_number'][0]['val'] not in (1, 2, 3): say('Rundenvariablen nicht eindeutig', v); leave(); sys.exit(1)
    r, t = (v[n][0]['addr'] for n in ('round_number', 'zombie_total')); f = ftp()
    a = send(f, 'w32 %x %x; w32 %x 0; wait 14000; r32 %x 1; r32 %x 1; dvar 19083c4 0; %s; god 1; wait 1000' % (r, nr - 1, t, r, t, phases.HOME), 40); m = re.search('%08x: ([0-9a-f]{8})' % r, a)
    if not m or int(m[1], 16) != nr: say('Runde nicht gesetzt', a[-300:]); f.quit(); leave(); sys.exit(1)
    say('Runde', nr, 'laeuft'); a = send(f, 'wait 46000; where', 62); say(a.strip()[-150:]); f.quit()
def leave():
    web('/xmb.ps3$exit'); time.sleep(20); x = state()[:22]; say('Ende:', x)
    if '(XMB)' in x: say('Takt im XMB', clock('500'))
if __name__ == '__main__':
    if sys.argv[1] == 'start': start(len(sys.argv) < 3 or sys.argv[2] != '0'); sys.exit(0)
    if sys.argv[1] == 'quit':
        import os
        if os.path.exists('@BO3@/build/anhalten.txt'): say('angehalten, das Spiel laeuft weiter'); sys.exit(9)      # a chain stops here, the match stays for another test
        leave(); sys.exit(0)
    if sys.argv[1] == 'clock': say('GPU %d, VRAM %d/%d' % clock(sys.argv[2] if len(sys.argv) > 2 else None)); sys.exit(0)
    if sys.argv[1] == 'hold':                             # autorun.py hold 700|500: into round 20 and stay there for tests
        assert sys.argv[2] in CLOCKS; start(False); round20(); say('Takt im Spiel', clock(sys.argv[2])); sys.exit(0)
    if sys.argv[1] == 'r20':                              # autorun.py r20 name phases rounds 700[,500]: each clock in the same match
        name, seq, n, K = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5].split(','); assert all(k in CLOCKS for k in K); start(False); round20()
        import subprocess
        for k in K:
            say('Takt im Spiel', clock(k)); time.sleep(5)
            r = subprocess.run([sys.executable, '@BO3@/src/phases.py', seq, n, name + '_' + k], capture_output=True, text=True, encoding='utf8'); say(r.stdout.strip()[-90:], r.stderr[-300:])
        f = ftp(); say(send(f, 'where; shot', 30).strip()[-120:]); time.sleep(2); picture(f, name); f.quit(); leave(); sys.exit(0)
    name, seq, n = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]); start(len(sys.argv) < 5 or sys.argv[4] != '0')
    import subprocess
    r = subprocess.run([sys.executable, '@BO3@/src/phases.py', ','.join(seq), str(n), name], capture_output=True, text=True, encoding='utf8'); say(r.stdout.strip()[-60:], r.stderr[-300:])
    leave()
