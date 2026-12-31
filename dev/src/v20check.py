"""v20check.py parts.json : asks the running game whether the parts of version 20 that work at map load have done their job (work memory of every graphics part, limit of the command memory, unknown figure programs)."""
import sys, json, re; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
from remote import send; from ps3 import ftp
P = json.load(open(A[0]))['parts']; W = {n: int(q['work'], 16) for n, q in P.items() if q.get('work') and n.split('_')[0] in ('vpregen', 'nach', 'fxp', 'mask', 'beweg', 'figs', 'hud3d', 'trim', 'near')}
cmd = ['r32 1b7e508 1', 'r32 2552460 1', 'r32 2c90e40 8', 'r32 1cc57fc 1', 'r32 1cc589c 1'] + ['r32 %x c' % a for a in W.values()]; f = ftp()
try: t = send(f, '; '.join(cmd + ['where']), 15, 1.5)
finally: f.quit()
V = {int(a, 16): [int(x, 16) for x in w.split()] for a, w in re.findall(r'^([0-9a-f]{8}): ((?:[0-9a-f]{8} ?)+)', t, re.M)}
def show(n, a, k=12): print('%-18s %x: %s' % (n, a, ' '.join('%x' % x for x in V.get(a, [])[:k])))
show('Grenze Speicher', 0x1b7e508); show('  Kopie', 0x2552460); show('Figurenprogramme', 0x2c90e40, 8); show('Listenauftrag', 0x1cc57fc); show('  Listenprogramm', 0x1cc589c)
for n, a in W.items(): show(n, a)
v = V.get(W.get('vpregen_vpregen'), []); g = V.get(0x1b7e508, [0])[0]
print('Eckpunktprogramme', v[:4], 'richtig' if v[2:4] == [42, 4] and v[1] >= 0x80 else 'ANDERS ALS ERWARTET (125 145 42 4)'); print('unbekannte Figurenprogramme', V.get(0x2c90e40, [0] * 3)[2], '| Grenze', 'richtig' if g == 0x36fb00 else 'ANDERS (%x)' % g); print(t.strip()[-120:])
