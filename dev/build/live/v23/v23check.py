"""v23check.py: verifies Version 23 (t44) new parts live on .101 (anw, glow1, down, schatten pool, ilists) + v20check."""
import sys, json, re
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ps3 import ftp
from remote import send

parts_path = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/patch/zm_t44.parts.json'
P = json.load(open(parts_path))['parts']
W = {k: int(P[k]['work'], 16) for k in ('anw_anw', 'glow1_glow', 'down_down', 'schatten_cut', 'ilists_ilists', 'nach_fixp', 'nach_cube') if P.get(k, {}).get('work')}

cmds = [f'r32 {a:x} 10' for a in W.values()]
if 'anw_anw' in W:
    cmds.append(f'r32 {W["anw_anw"] + 0x98:x} 4')
if 'schatten_cut' in W:
    cmds.append(f'r32 {W["schatten_cut"] + 0x60:x} 8')
f = ftp()
try:
    t = send(f, '; '.join(cmds + ['where']), 20, 1.5)
finally:
    f.quit()

V = {int(a, 16): [int(x, 16) for x in w.split()] for a, w in re.findall(r'^([0-9a-f]{8}): ((?:[0-9a-f]{8} ?)+)', t, re.M)}
for k, a in W.items():
    vals = V.get(a, [])
    print(f'{k:15s} {a:08x}: ' + ' '.join(f'{x:x}' for x in vals[:10]))
if 'anw_anw' in W:
    a = V.get(W['anw_anw'] + 0x98, [0]*4)
    print(f'  anw:   frames={a[0]} early_srv={a[1]} early_own={a[2]} deferred_notes={a[3]}')
if 'glow1_glow' in W:
    g = V.get(W['glow1_glow'], [0]*8)
    print(f'  glow1: off={g[0]} split={g[1]} drawn={g[2]} left={g[3]} installed={g[4]} unknown={g[5]}')
if 'down_down' in W:
    d = V.get(W['down_down'], [0]*8)
    print(f'  down:  mode={d[0]} done={d[1]} left={d[2]} why={d[3]} installed={d[4]} unknown={d[5]}')
if 'schatten_cut' in W:
    s = V.get(W['schatten_cut'] + 0x60, [0]*8)
    print(f'  schatten+0x60 (w24..w31): ' + ' '.join(f'{x:x}' for x in s[:8]) + f' (state={s[0]}, peak={s[4]:x})')
print(t.strip()[-120:])
