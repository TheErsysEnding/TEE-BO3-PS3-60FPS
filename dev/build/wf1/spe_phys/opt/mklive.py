"""mklive.py kind prefix dir: live form (partlive) of an overlay made by mkover: overlay as .S, resident words as places, the call of the glue as one 'code' word"""
import json, struct, sys, os; sys.path.insert(0, '..')
from spuisa import *; from lst import image
def live(kind, pre, d, base, dummies=600):
    J = json.load(open(pre + '.json')); img = words(image(kind)); os.makedirs(d, exist_ok=True); ea = lambda a: base + a - 0x4000; O = words(open(pre + '_ovl.bin', 'rb').read())
    with open('%s/%s_ovl.S' % (d, kind), 'w', newline='\n') as f:
        f.write('# fast ways of the SPE program nuge_%s, made by opt/mkover.py; %d bytes, fetched by the program itself (glue words)\n .globl %s_ovl\n%s_ovl:\n' % (kind, 4 * len(O), kind, kind))
        for k in range(0, len(O), 8): f.write(' .long ' + ','.join('0x%08x' % x for x in O[k:k + 8]) + '\n')
    P = []; use = set()
    def put(a, x): P.append(['%x' % ea(a), '%08x' % img[(a - 0x4000) >> 2], x]); use.add(a)
    for a, x in J['first'].items(): put(int(a, 16), x)
    res = {int(a, 16): x for a, x in J['resident'].items()}; call = {int(a, 16): x for a, x in J['call'].items()}; a = 0x4100
    for _ in range(dummies if J['first'] else 0):                                            # words that stay the same: time between the jumps and the words behind them
        while a in res or a in use or a in call: a += 4
        put(a, '%08x' % img[(a - 0x4000) >> 2]); a += 4
    for a, x in sorted(res.items()): put(a, x)
    c = [('%x' % ea(a), '%08x' % img[(a - 0x4000) >> 2], x) for a, x in call.items()]
    note = 'fast ways of nuge_%s. After the upload once: words 1 (glue words into places that nobody uses then). Switch: old = %s | new = %s. Never words 0 while the switch is on.' % (kind, ' ; '.join('code %s %s' % (a, o) for a, o, n in c), ' ; '.join('code %s %s' % (a, n) for a, o, n in c))
    json.dump({'note': note, 'at': J['ea'].replace('0x', ''), 'work': '2c9e200', 'parts': {kind: {'files': ['build/wf1/spe_phys/%s/%s_ovl.S' % (os.path.basename(os.path.normpath(d)), kind)], 'places': P}}, 'variants': {'0': [], '1': [kind]}}, open('%s/live.json' % d, 'w', newline='\n'), indent=1); print(note); return c
if __name__ == '__main__': live(sys.argv[1], sys.argv[2], sys.argv[3], {'phys': 0xc48280, 'coll': 0xc59f80}[sys.argv[1]])
