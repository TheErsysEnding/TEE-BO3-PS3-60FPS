"""Read only status check of the BO3 console: files, checksums, logs. look.py outdir"""
import ftplib, io, hashlib, time, glob, sys, os
sys.stdout.reconfigure(encoding='utf8', errors='replace'); out = sys.argv[1]
import sys; sys.path.insert(0, '@BO3@/src'); import ps3; f = ps3.ftp()
known = {hashlib.sha256(open(p, 'rb').read()).hexdigest(): p[19:] for p in glob.glob('@BO3@/PS3/*/*') + glob.glob('@BO3@/input/*.BIN')}
def ls(p):
    L = []
    try: f.cwd(p); f.retrlines('LIST', L.append)
    except Exception as x: L = ['FEHLER %s' % x]
    time.sleep(.5); return L
def get(p):
    b = io.BytesIO(); f.retrbinary('RETR ' + p, b.write, 65536); time.sleep(.5); return b.getvalue()
G = '/dev_hdd0/game/BLES02166/USRDIR'; t = ls('/dev_hdd0/tmp'); g = ls(G)
print('\n'.join(l for l in g if 'EBOOT' in l or 'tee_' in l)); print('\n'.join(l for l in t if any(k in l for k in ('tee_', 'turnoff', 'wmtmp', 'wm_config'))))
b = get(G + '/EBOOT.BIN'); h = hashlib.sha256(b).hexdigest(); print('EBOOT.BIN aktiv:', len(b), known.get(h, 'unbekannt ' + h))
for d, L in (('/dev_hdd0/tmp', t), (G, g)):
    for l in L:
        n = l.split()[-1]
        if n.startswith('tee_bo3'):
            b = get(d + '/' + n); open(out + '/' + n, 'wb').write(b); print(n, len(b), known.get(hashlib.sha256(b).hexdigest(), ''))
            if n.endswith('.err'): print('  ', b.hex(' ', 4))
            if n.endswith('.txt'): print(b[-1800:].decode('latin1'))
f.quit()
