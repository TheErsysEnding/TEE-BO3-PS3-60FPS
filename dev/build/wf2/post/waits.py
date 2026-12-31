"""WAIT_FOR_IDLE, semaphores, clears, cache flushes per step in the recordings"""
from pm import *; import collections
for r in ('hf0', 'hf1', 'frame2'):
    m = M(r, None); start = best(m); base, slot = m.h[14], m.h[15]; st = []; C = collections.OrderedDict()
    for a, me, V in walk(m, start):
        if isinstance(me, str) or me >= 0x20000: continue
        me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 96
            if 0 <= k < 96:
                if k & 1: st and st[-1] == k >> 1 and st.pop()
                else: st.append(k >> 1)
            continue
        nm = {0x110: 'WFI', 0x68: 'SEM_OFF', 0x6c: 'SEM_ACQ', 0x64: 'sem64', 0x1d94: 'CLEAR', 0x1fd8: 'tex cache', 0x1d6c: 'BE offset', 0x1d70: 'BE release', 0x1d74: 'TEX release', 0x1710: 'vtx cache', 0x1714: 'vtx inval', 0x100: 'NOP100', 0x50: 'REF', 0x1fec: 'INVAL_ZC', 0x1d84: 'zcull', 0x1d8c: 'z clear'}.get(me)
        if nm: C.setdefault(tuple(st[-1:]), collections.Counter())[nm] += 1
    print(r); [print('   ', NAMES[k[0]][:24] if k else 'outside', dict(v)) for k, v in C.items()]
