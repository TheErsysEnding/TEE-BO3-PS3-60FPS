"""hooks.py: does any part of the project change a word in the functions that carry my places (or that my code calls)?  A jump at the first instruction of such a function would make my hook dead"""
import json, glob, os
FN = {'3c695c mask list': (0x3c695c, 0x3c6b40), '3ce6d0 scene': (0x3ce6d0, 0x3cfae0), '3c81a0 triangle': (0x3c81a0, 0x3c8460), '3db670 flush': (0x3db670, 0x3db9a8), '3db9a8 flush all': (0x3db9a8, 0x3dbb28), '3dbb28 begin': (0x3dbb28, 0x3dbcb8), '421110 technique': (0x421110, 0x421300), '425580 word 0': (0x425580, 0x425910), '427510 clear': (0x427510, 0x4279bc), '420f34': (0x420f34, 0x421110), '4207fc': (0x4207fc, 0x420e74), '420438': (0x420438, 0x4207fc), '420180': (0x420180, 0x420438), '42a208 42a4a0': (0x42a208, 0x42a700), '424890 424e30': (0x424890, 0x425580)}
seen = {}; nf = 0
for g in ['@BO3@/build/live/all18.json'] + sorted(glob.glob('@BO3@/build/wf2/**/*.json', recursive=True)) + sorted(glob.glob('@BO3@/build/wf1/*/part*.json')):
    g = g.replace(os.sep, '/')
    if '/attack_cond/' in g or os.path.getsize(g) > 4e6: continue
    try: K = json.load(open(g, encoding='utf8'))
    except Exception: continue
    if not isinstance(K, dict) or not isinstance(K.get('parts'), dict): continue
    nf += 1; L = [(n, q) for n, p in K['parts'].items() if isinstance(p, dict) and isinstance(p.get('places'), list) for q in p['places']] + [('words', q) for q in (K.get('words') if isinstance(K.get('words'), list) else [])]
    for n, q in L:
        if not isinstance(q, list) or len(q) != 3 or not isinstance(q[0], str): continue
        try: a = int(q[0], 16)
        except ValueError: continue
        for f, (lo, hi) in FN.items():
            if lo <= a < hi: seen.setdefault((f, q[0], str(q[2])), set()).add(g[23:].replace('.json', '') + ':' + n)
print('part files', nf)
for k, v in sorted(seen.items()): print(k, len(v), sorted(v, key=len)[:3])
