"""Puts one of my test versions on the console and reads everything back: up.py "Folder in PS3"
Only in the XMB, only over one of my own versions (originals "or/mp/zm EBOOT.BIN" are never touched)."""
import sys, hashlib, glob, time, json, os; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import *
P = '@BO3@/PS3/'; G = '/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN'; h = lambda b: hashlib.sha256(b or b'').hexdigest()
if '(XMB)' not in state(): print('nicht im XMB, nichts gemacht'); sys.exit(1)
mine = {h(open(p, 'rb').read()): p.replace('\\', '/').split('/')[-2] for p in glob.glob(P + '*/EBOOT.BIN')}
# every version I put there myself stays known by its full checksum, also after a new build has replaced the local file
MINE = '@BO3@/build/hochgeladen.json'; known = json.load(open(MINE)) if os.path.exists(MINE) else {}; mine = dict(known, **mine)
new = open(P + sys.argv[1] + '/EBOOT.BIN', 'rb').read(); f = ftp(); old = h(get(f, G))
if old not in mine: print('auf der Konsole liegt keine Fassung von mir, nichts gemacht', old[:16]); f.quit(); sys.exit(1)
print('bisher:', mine[old])
J = [(G, new)] + [(T + n, open(P + 'dev_hdd0-tmp/' + n, 'rb').read()) for n in ('tee_bo3_auto.sprx', 'tee_bo3_auto_r4.sprx')]
for r, b in J:
    time.sleep(1); put(f, b, r); time.sleep(1); ok = h(get(f, r)) == h(b); print(r.split('/')[-1], len(b), 'gleich' if ok else 'FEHLER')
    if not ok: f.quit(); sys.exit(1)
f.quit(); known[h(new)] = mine[h(new)]; json.dump(known, open(MINE, 'w', newline='\n'), indent=1); print('jetzt:', mine[h(new)])
