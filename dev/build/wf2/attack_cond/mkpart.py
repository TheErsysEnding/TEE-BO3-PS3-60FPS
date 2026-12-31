"""mkpart.py: writes live_a.json (repaired part A alone, for the console test) and part.json (A to D together, for the patch) from words.json (mk.py)"""
import json
A = '@BO3@/build/wf2/attack_cond/'; BASE = {'depth': 0xbc8280, 'lit': 0xb81e80}; ORG = {'depth': 0x968, 'lit': 0x1838}; R = json.load(open(A + 'words.json')); F = ['build/wf2/attack_cond/words.S']
P = {'move': [], 'count': [], 'ask': [], 'order': [['bde044', '00000001', '00000002'], ['bde048', '00000002', '00000001']]}
for p in R:
    for a, o, n in R[p]:
        if o != n: P[{'depth': 'count', 'lit': 'ask'}[p] if a == ORG[p] + 12 else 'move'].append(['%x' % (BASE[p] + a), '%08x' % o, '%08x' % n])
B = [['bc8e70', '040003d3', '5c010353'], ['bc8e94', '12000f17', '5934c3d3'], ['b83940', '040003d3', '5c010353'], ['b83964', '12000e15', '5934c3d3'], ['ba3758', '040003d3', '5c010353'], ['ba377c', '12000f17', '5934c3d3']]
def out(f, C):
    q = lambda n, p: '  "%s": {%s "places": [\n    %s]}' % (n, ''.join('"%s": %s, ' % (k, json.dumps(v)) for k, v in p.items() if k != 'places'), ',\n    '.join(', '.join(json.dumps(x) for x in p['places'][i:i + 4]) for i in range(0, len(p['places']), 4)))
    open(A + f, 'w', newline='\n').write('{%s\n "parts": {\n%s},\n "variants": %s}\n' % (''.join('"%s": %s, ' % (k, json.dumps(v)) for k, v in C.items() if k not in ('parts', 'variants')), ',\n'.join(q(n, p) for n, p in C['parts'].items()), json.dumps(C['variants'])))
    json.load(open(A + f)); print(f, {n: len(p['places']) for n, p in C['parts'].items()})
W = {n: {'files': F, 'places': v} for n, v in P.items()}
out('live_a.json', {'note': "repaired counters for the movable models (count2.S), same switches as sim's part.json: 0 game, 1 on, 2 installed but off, 3 only counters, 4 on + order, 5 off + order, 6 only the order", 'at': 'dc3000', 'work': '2c9b600', 'parts': W,
     'variants': {'0': [], '1': ['move', 'count', 'ask'], '2': ['move'], '3': ['move', 'count'], '4': ['move', 'count', 'ask', 'order'], '5': ['move', 'order'], '6': ['order']}})
if __name__ == '__main__':
    import os
    if os.path.exists(A + 'parts_cd.json'):
        X = json.load(open(A + 'parts_cd.json')); Q = dict(W); Q['grenze'] = {'files': F, 'places': B}; Q.update(X['parts'])
        out('part.json', {'note': X['note'], 'at': X['at'], 'work': X['work'], 'parts': Q, 'variants': {'0': [], '1': list(Q)}})
