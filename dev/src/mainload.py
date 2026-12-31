"""Main thread proposals (build/agent_main) in the running match: mainload.py on | off [P1,P4,...]  (P3 only when named).   Switch word 0x2c9e810: a set bit = routine off (3f = all off, 0 = all on)"""
import sys, struct, json; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ldfile import *; from ps3 import *; from rd import R
J = json.load(open('@BO3@/build/agent_main/caves.json')); KEEP = '@BO3@/build/agent_main/before%s.json' % ('_' + sys.argv[2].replace(',', '_') if len(sys.argv) > 2 else ''); h = lambda s: int(s, 16)
CAVE = sorted((h(a), h(n)) for a, o, n in J['cave']); PAT = [(h(p[0]), h(p[1]), h(p[2])) for k in (sys.argv[2].split(',') if len(sys.argv) > 2 else ('P1', 'P4', 'P5', 'P6', 'P2')) for p in J[k]]; SW = h(J['switch_word'])
if __name__ == '__main__':
    exe = open('@BO3@/input/EBOOT.elf', 'rb').read()
    for a, o, n in PAT: assert struct.unpack('>I', exe[a - 0x10000:a - 0xfffc])[0] == o, hex(a)
    assert [a for a, _ in CAVE] == list(range(CAVE[0][0], CAVE[0][0] + 4 * len(CAVE), 4)); f = ftp(); now = {a: v[0] for a, v in R(f, [(a, 1) for a, *_ in PAT]).items()}
    print('Stellen, an denen die Messfassung etwas anderes hat:', ['%x %08x' % (a, now[a]) for a, o, n in PAT if now[a] not in (o, n)])
    if sys.argv[1] == 'on':
        if all(now[a] != n for a, o, n in PAT):
            z = R(f, [(CAVE[0][0], 8), (CAVE[-1][0] - 28, 8), (0x2c9e800, 8), (0x2c9ec40, 8)]); mine = z[CAVE[0][0]] == [w for _, w in CAVE[:8]] and z[CAVE[-1][0] - 28] == [w for _, w in CAVE[-8:]]; assert mine or not any(x for v in z.values() for x in v), z; json.dump({'%x' % a: v for a, v in now.items()}, open(KEEP, 'w'))
        print(load(f, [words(SW, 0x3f), words(0x2c9e800, 3), words(0x2c9e814, 0), (CAVE[0][0], struct.pack('>%dI' % len(CAVE), *[w for _, w in CAVE]))] + [words(a, n) for a, o, n in PAT])[-130:])
    else: print(load(f, [words(SW, 0x3f)])[-130:]); import time; time.sleep(1); print(load(f, [words(h(a), v) for a, v in json.load(open(KEEP)).items()])[-130:])
    f.quit()
