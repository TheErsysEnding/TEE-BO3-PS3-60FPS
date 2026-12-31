"""user107.py look | put "Folder" | log name : the user's own console (@PS3_MAIN@, the user allowed the upload on 2026-12-31 00:53). Slow, one connection at a time; only the EBOOT of BLES02166 and my own plugin files; nothing is started, stopped or switched there."""
import sys, hashlib, glob, time, json, os; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True); A = sys.argv[1:]; sys.argv = ['x']
import ftplib; ftplib.FTP.__init__.__kwdefaults__['encoding'] = 'latin1'; import ps3; ps3.IP = '@PS3_MAIN@'; from ps3 import *
P = '@BO3@/PS3/'; U = '/dev_hdd0/game/BLES02166/USRDIR/'; G = U + 'EBOOT.BIN'; h = lambda b: hashlib.sha256(b or b'').hexdigest(); MINE = '@BO3@/build/hochgeladen.json'
def known():
    m = {h(open(p, 'rb').read()): p.replace('\\', '/').split('/')[-2] for p in glob.glob(P + '*/EBOOT.BIN')}; return dict(json.load(open(MINE)) if os.path.exists(MINE) else {}, **m)
st = state(); print('Zustand:', st[:80])
if A[0] == 'look':
    f = ftp(); f.encoding = 'latin1'; L = []; f.retrlines('LIST ' + U, L.append); print('\n'.join(x[-90:] for x in L if 'EBOOT' in x or 'tee' in x)); L = []; f.retrlines('LIST /dev_hdd0/tmp', L.append); print('\n'.join(x[-90:] for x in L if 'tee_' in x)); old = h(get(f, G)); print('jetzt dort:', known().get(old, 'unbekannt ' + old[:16])); f.quit()
elif A[0] == 'put':
    if '(XMB)' not in st: print('nicht im XMB, nichts gemacht'); sys.exit(1)
    m = known(); new = open(P + A[1] + '/EBOOT.BIN', 'rb').read(); f = ftp(); old = h(get(f, G)); print('bisher:', m.get(old, 'unbekannt ' + old[:16]))
    if old not in m: print('dort liegt keine Fassung von mir, nichts gemacht'); f.quit(); sys.exit(1)
    for r, b in [(G, new)] + [(T + n, open(P + 'dev_hdd0-tmp/' + n, 'rb').read()) for n in ('tee_bo3_auto.sprx', 'tee_bo3_auto_r4.sprx')]:
        time.sleep(1); put(f, b, r); time.sleep(1); ok = h(get(f, r)) == h(b); print(r.split('/')[-1], len(b), 'gleich' if ok else 'FEHLER')
        if not ok: f.quit(); sys.exit(1)
    f.quit(); k = json.load(open(MINE)); k[h(new)] = A[1]; json.dump(k, open(MINE, 'w', newline='\n'), indent=1); print('jetzt:', A[1])
elif A[0] == 'log':
    f = ftp(); b = get(f, T + 'tee_bo3_auto.txt'); f.quit(); open('@BO3@/logs/user107_%s.txt' % A[1], 'wb').write(b); print(len(b), 'Byte')
