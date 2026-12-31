"""perdraw.py rec: commands per draw and step: words, methods, program changes, textures, constants; also split into skipped (condition false) and drawn"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1] if len(sys.argv) > 1 else 'frame2'; m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; st = 0; A = collections.defaultdict(collections.Counter); cur = None
rep = lambda k: struct.unpack('>4I', m.b(0x39d00000 + 16 * k, 16))[2]; P = collections.Counter(); on = 1; seq = []; EX = {}
for a, me, V in walk(m, H[0]):
    if isinstance(me, str): break
    k = me & 0x1ffff
    if k == 0x1800:
        q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
        if 0 <= q < 96:
            if q % 2 == 0: st = q // 2
            continue
    c = A[st]; c['words'] += 1 + len(V); c['methods'] += 1; P['words'] += 1 + len(V); P['methods'] += 1; seq.append('%x:%d' % (k, len(V)))
    if k == 0x8e4: c['fp'] += 1; P['fp'] += 1
    if k == 0x1efc: c['upl'] += 1; c['uplw'] += len(V) - 1; P['upl'] += 1; P['uplw'] += len(V) - 1
    if 0x1a00 <= k < 0x1c00: c['tex'] += 1; P['tex'] += 1
    if k == 0xb80 or k == 0xb00 or 0xb00 <= k < 0xc00: c['vp'] += 1; P['vp'] += 1
    if k in (0x1680, 0x1684) or 0x1680 <= k < 0x16c0: c['vtx'] += 1
    if k == 0x1fd8: c['texinv'] += 1
    if k == 0x1e98:
        if V[0] >> 24 == 2: on = rep((V[0] & 0xffffff) >> 4) != 0; c['cond'] += 1
        else: on = 1
    if k == 0x1808 and V[0] == 0:
        c['draws'] += 1; w = 'on' if on else 'off'; c[w] += 1; c[w + ' words'] += P['words']; c[w + ' fp'] += P['fp']; c[w + ' upl'] += P['upl']; c[w + ' uplw'] += P['uplw']; c[w + ' tex'] += P['tex']; c[w + ' vp'] += P['vp']
        t = ' '.join(seq); EX.setdefault(st, collections.Counter())[t] += 1; P.clear(); seq = []
print('%-4s %5s %5s %5s | words %7s per draw %6s | fp upl uplw tex vp per draw: drawn / skipped' % ('step', 'draws', 'cond', 'off', '', ''))
for s in sorted(A):
    c = A[s]
    if not c['draws']: continue
    f = lambda w: '%5d draws %6.1f words %.2f fp %.2f upl (%.1f w) %.2f tex %.2f vp' % (c[w], c[w + ' words'] / max(1, c[w]), c[w + ' fp'] / max(1, c[w]), c[w + ' upl'] / max(1, c[w]), c[w + ' uplw'] / max(1, c[w]), c[w + ' tex'] / max(1, c[w]), c[w + ' vp'] / max(1, c[w]))
    print('%2d %-22s cond %5d words %7d | on %s | off %s' % (s, NAMES[s][:22], c['cond'], c['words'], f('on'), f('off')))
if len(sys.argv) > 2:
    for s in map(int, sys.argv[2].split(',')):
        for t, n in EX[s].most_common(4): print(s, n, t[:900])
