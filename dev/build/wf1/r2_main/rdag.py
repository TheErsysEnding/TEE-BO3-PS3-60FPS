"""rdag.py [first] : for every step of the scene the LATER steps that conflict with it (what forbids to do it later), with the time of the step fire / calm"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from dag import *
TM = {'16e030': '.296/.335', '16e2b4': '1.284/.722', '16e2d0': '2.563/.943', '16e524': '.041/.035', '16e5f0': '.033/.040', '16e7a8': '.367/.467', '16e7d0': '3.456/3.814', '16e820': '.033/.047', '16e830': '.036/.005', '16e83c': '.198/.241', '16eae8': '.299/.333', '16eb00': '.086/.062', '16eb20': '.275/.313', '16eb48': '1.338/0', '16ebe0': '.050/.060', '16ecb4': '.053/.072', '16ece8': '.089/.062', '16ef30': '.018/.025', '16f044': '.118/0', '16f050': '.015/.005', '16f084': '.246/.109', '16f0a4': '.009/.012', '16f0b0': '.024/.020', '16f0ec': '.009/.027', '16f104': '43e7f0', '16f144': '.018/.010', '16f168': '43e910', '16f218': '.929/.841', '16f234': '.030', '16f278': '.062/.112', '16f42c': '8.04/5.81'}
if __name__ == '__main__':
    T = table(); C = conflicts(T, sys.argv[1] if len(sys.argv) > 1 else 'start'); names = []
    for s in T:
        for q in T[s]:
            if q[0] not in names: names.append(q[0])
    for n in names:
        L = [(m, d) for (m, n2), d in C.items() if n2 == n]
        if L or n in TM: print(n, TM.get(n, ''), '->', '; '.join('%s %s' % (m, ','.join(sorted({k for v in d.values() for k, x in zip(('WR', 'RW', 'WW'), v) if x}))) for m, d in L)[:420])
