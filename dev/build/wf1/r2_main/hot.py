"""hot.py lo hi [min ms]: samples per instruction in an address range of the newest measured build (bo3zmt34m), main thread; words from the build's ELF (own code) with objdump text"""
import sys, os, collections, subprocess; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, prof, json
from csites import load
from elfppc import Elf
E = Elf(os.environ.get('HOTELF', '@BO3@/build/patch/zm_t34.elf'))
def dis(lo, hi, elf=None):
    p = (elf or os.environ.get('HOTELF', '@BO3@/build/patch/zm_t34.elf')).replace('C:/', '/mnt/c/')
    r = subprocess.run(['wsl', '-e', 'sh', '-c', '/usr/local/ps3dev/ppu/bin/ppu-objdump -d -M cell --start-address=0x%x --stop-address=0x%x %s' % (lo, hi, p)], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace').stdout; D = {}
    for l in r.splitlines():
        q = l.split('\t')
        if len(q) >= 3 and q[0].strip().endswith(':'): D[int(q[0].strip()[:-1], 16)] = ' '.join(q[2:])
    return D
if __name__ == '__main__':
    lo, hi = int(A[0], 16), int(A[1], 16); mn = float(A[2]) if len(A) > 2 else 0.004; th = A[3] if len(A) > 3 else 'main'; D = dis(lo, hi)
    R = []
    for n in ('v20_1', 'v20_0'):
        P, us = load(n, th); C = collections.Counter(int(x) for x in P[:, 0] if lo <= x < hi); R.append((C, us)); print(n, 'awake here %.3f ms' % (sum(C.values()) * us))
    for a in range(lo, hi, 4):
        x = [r[0].get(a, 0) * r[1] for r in R]
        print('%x %s %s  %s' % (a, '%6.3f' % x[0] if x[0] >= mn else '      ', '%6.3f' % x[1] if x[1] >= mn else '      ', D.get(a, '')))
