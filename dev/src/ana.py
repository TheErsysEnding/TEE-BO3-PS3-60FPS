"""Overview of a profiler log: ana.py log [detail t1 t2]"""
import re, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf8', errors='replace')
s = open(sys.argv[1], encoding='latin1').read(); W = []
for b in s.split('\n=== ')[1:]:
    L = b.split('\n'); w = {'t': int(re.match(r't=(\d+)', L[0])[1]), 'J': {}, 'P': {}, 'H': {}, 'raw': b}; k = re.search(r'PHASE (\S+)', L[0]); w['phase'] = k[1] if k else None
    m = re.search(r'FPS\s+([\d.]+).*Mittel\s+([\d.]+) min\s+([\d.]+) max\s+([\d.]+)', L[0]); w['fps'], w['ms'], w['min'], w['max'] = map(float, m.groups())
    g = lambda p, d=None: (lambda q: float(q[1]) if q else d)(re.search(p, b))
    w['spe'] = g(r'SPE belegt\s+([\d.]+)'); w['starve'] = g(r'wartet\s+([\d.]+)'); w['rsx'] = g(r'puffer leer\s+([\d.]+)'); w['idle'] = g(r'PPE-Leerlauf\s+([\d.]+)%'); w['ppej'] = g(r'PPE-Jobs im Mittel\s+([\d.]+)'); w['self'] = g(r'Messaufwand\s+([\d.]+)')
    w['hist'] = re.search(r'Verteilung (.*)', b)[1]; w['wk'] = [float(x) for x in re.findall(r'T0000[0-9a-f]+=\s*([\d.]+)%', b)]
    for l in L:
        m = re.match(r'J\s+(\d+\.\d\d)\s*(\d+\.\d\d) (\S+)\s+(\S+)', l)
        if m: w['J'][m[4]] = (float(m[1]), float(m[2]), m[3])
        m = re.match(r'H\s+([\d.]+) (\S+)', l)                    # jobs the main thread runs itself while waiting
        if m: w['H'][m[2]] = (float(m[1]),)
        m = re.match(r'P\s+(\d+\.\d\d)\s*(\d+\.\d\d)\s*(\d+\.\d\d) (\w+)\s+(\w+) (\w+) ?(.*)', l)
        if m: w['P'][m[5]] = (float(m[1]), float(m[2]), float(m[3]), m[4], m[6], m[7])
    if not w['fps'] and '005b5dec' in w['P']:                   # build without the swap timer: frames = calls of Com_Frame, values were sums
        n = w['P']['005b5dec'][1]; w['frames'] = n; w['ms'] = w['P']['005b5dec'][0] / n; w['fps'] = 1000 / w['ms']
        for d in ('J', 'H'): w[d] = {k: (v[0] / n,) + v[1:] for k, v in w[d].items()}
        w['P'] = {k: (v[0] / n, v[1] / n) + v[2:] for k, v in w['P'].items()}
    W.append(w)
if __name__ == '__main__':
    if len(sys.argv) < 4:
        for w in W: print('t=%4d fps %5.1f ms %6.2f max %6.1f | SPE %4.2f warten %5.1f%% | PPE-Jobs %4.2f Leerlauf %5s | RSX leer %5.1f%% | Mess %4.2f%%' % (w['t'], w['fps'], w['ms'], w['max'], w['spe'], w['starve'], w['ppej'], w['idle'] if w['idle'] is not None else '-', w['rsx'] or 0, w['self']))
    else:
        for w in W:
            if int(sys.argv[2]) <= w['t'] <= int(sys.argv[3]): print(w['raw'][:int(sys.argv[4]) if len(sys.argv) > 4 else 6000])
