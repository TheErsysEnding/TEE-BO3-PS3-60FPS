"""Faster figures for the running match (everything only in memory, nothing on the disk of the game):
  figload.py on    -> new job programs into unused memory, vertex programs with both ways, room for the bone commands; the bone job is switched
  figload.py use 1 -> the drawing jobs use the constants, use 0 -> texture as before (vertex programs keep both ways)
  figload.py off   -> everything back to the original
Needs fresh memory copies (heapdump.py 30400000 / 32400000 / 34400000 2000000) and plugin version 11."""
import sys, struct, glob, time; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/spu'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from vpopt import *; import ldfile
NEW = '@BO3@/build/spe/new/'; ROOM, OLD, LEN = 0x379b00, 0x3c0000, 288000
PRG = {'r_model_skin': (0x1cc5890, 0xbde180, 0x32a10000), 'r_draw_lit': (0x1cc57f0, 0xb81e80, 0x32a20000), 'r_draw_depth': (0x1cc5868, 0xbc8280, 0x32a50000)}
LIMIT = (0x1b7e508, 0x2552460); POOL = (0x1997400 + 0xca508, 0x1a8ac80 + 0xca508)
def heap(a, n):
    for p in glob.glob('@BO3@/build/heap/*.bin'):
        b = int(p.replace('\\', '/').split('/')[-1][:-4], 16); d = open(p, 'rb').read()
        if b <= a and a + n <= b + len(d): return d[a - b:a - b + n]
def make(pools):
    P = load(); on = []; off = []; n = 0
    for name, (rec, old, new) in PRG.items():
        d = open(NEW + name + '.bin', 'rb').read(); z = heap(new, len(d)); assert z is not None and (not any(z) or z[:64] == d[:64]), name + ': Speicher nicht frei'; on.append((new, d))
    ret = struct.pack('>I', 0x20000) * (LEN // 4)
    for p in pools: on.append((p + ROOM, ret))
    for a, q in sorted(P.items()):
        if not any(w[1] >> 22 & 31 == 25 for w in q[0]): continue
        try: W, N, O = level2(q[0], q[1])
        except NoMatch as x:
            if ' b1' in str(x) or dec(q[0][0])[0].startswith('MUL'): print('%x schon umgeschrieben?' % a); continue
            raise
        B = block2(W, N, q[3]); on.append((a, struct.pack('>%dI' % len(B), *B))); off.append((a, q[3])); n += 1
    print(n, 'Figurenprogramme'); assert n >= 50
    for x in LIMIT: on.append(ldfile.words(x, ROOM)); off.append(ldfile.words(x, OLD))
    on.append(ldfile.words(PRG['r_model_skin'][0] + 12, PRG['r_model_skin'][2])); off.append(ldfile.words(PRG['r_model_skin'][0] + 12, PRG['r_model_skin'][1])); return on, off
def use(f, v):
    from remote import send
    return send(f, '\n'.join('w32 %x %x' % (PRG[n][0] + 12, PRG[n][2 if v else 1]) for n in ('r_draw_lit', 'r_draw_depth')), 20, 1.5)
if __name__ == '__main__':
    from ps3 import ftp; from rd import R
    f = ftp(); A = [(p, 1) for p in POOL] + [(x, 1) for x in LIMIT] + [(r[0] + 12, 1) for r in PRG.values()]; r = R(f, A); v = [r[a][0] for a, _ in A]; print(['%x' % x for x in v])
    if sys.argv[1] == 'use': print(use(f, sys.argv[2] == '1').strip()[-60:])
    else:
        on, off = make(v[:2]); print(len(on), 'Bloecke', sum(len(b) for a, b in on), 'Byte')
        if sys.argv[1] == 'on':
            assert v[2] in (OLD, ROOM) and v[4:] == [r[1] for r in PRG.values()], 'unerwarteter Zustand'
            print(ldfile.load(f, on).strip()[-80:])
        elif sys.argv[1] == 'off':
            print(use(f, False).strip()[-60:]); time.sleep(.5); print(ldfile.load(f, off).strip()[-80:])
        elif sys.argv[1] == 'dry': print('nur gerechnet')
    f.quit()
