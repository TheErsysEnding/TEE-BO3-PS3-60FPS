"""whodef.py: which code touches the bytes e4..10b of an element definition: for every access with such an offset print the origin of the base register (backwards, simple)"""
import re, sys, struct, subprocess
b = open('@BO3@/build/patch/zm_all10.elf', 'rb').read()
import numpy as np
W = np.frombuffer(b[:0x9f0000], '>u4')
def w(a): return int(W[(a - 0x10000) // 4])
lo, hi = 0x274000, 0x296000
fs = [a for a in range(lo, hi, 4) if w(a) >> 16 == 0xf821 and w(a) & 3 == 1]
fs += [0x43d000]
def fn(a):
    q = [f for f in fs if f <= a]; return q[-1] if q else lo
mul = [a for a in range(lo, hi, 4) if w(a) >> 26 == 7 and w(a) & 0xffff == 0x21c]; add = [a for a in range(lo, hi, 4) if w(a) >> 26 == 14 and w(a) & 0xffff == 0x21c]
F = {}
for a in mul: F.setdefault(fn(a), [[], [], []])[0].append(a)
for a in add: F.setdefault(fn(a), [[], [], []])[1].append(a)
for a in range(lo, hi, 4):
    x = w(a); op = x >> 26; d = x & 0xffff
    if op in (32, 33, 34, 35, 36, 37, 38, 40, 41, 42, 44, 48, 52) and 0xe4 <= d <= 0x10b and (x >> 16 & 31) != 1: F.setdefault(fn(a), [[], [], []])[2].append('%x:%d+%x(r%d)' % (a, op, d, x >> 16 & 31))
    if op == 58 and 0xe4 <= (d & ~3) <= 0x10b: F.setdefault(fn(a), [[], [], []])[2].append('%x:ld+%x(r%d)' % (a, d & ~3, x >> 16 & 31))
    if op == 14 and 0xe4 <= d <= 0x10b and (x >> 16 & 31) not in (0, 1): F.setdefault(fn(a), [[], [], []])[2].append('%x:addi+%x(r%d)' % (a, d, x >> 16 & 31))
for f in sorted(F):
    m, ad, l = F[f]
    print('%x' % f, 'mulli 21c:', ' '.join('%x' % a for a in m), '| addi 21c:', ' '.join('%x' % a for a in ad), '|', ' '.join(l))
