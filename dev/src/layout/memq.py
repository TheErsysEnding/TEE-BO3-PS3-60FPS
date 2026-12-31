"""memq.py addr ...: free memory of the running game (call 352) and page size of the given addresses (call 351).  Scratch words at 2c9f800"""
import sys, re; sys.path.insert(0, '@BO3@/src'); A = [int(x, 16) for x in sys.argv[1:]]; sys.argv = ['x']; from remote import send; from ps3 import *
f = ftp(); S = 0x2c9f800; c = 'sys 352 %x; r32 %x 2; ' % (S, S)
for a in A: c += 'w32 %x 0; sys 351 %x %x; r32 %x 6; ' % (S + 16, a, S, S)
o = send(f, c, 40, 4); f.quit(); L = [l for l in o.split('\n') if re.match(r'(sys|0?2c9f8)', l)]; w = L[1].split(': ')[1].split(); print(L[0], ' Speicher gesamt %d KB, frei %d KB' % (int(w[0], 16) >> 10, int(w[1], 16) >> 10))
for a, r, m in zip(A, L[2::2], L[3::2]): w = m.split(': ')[1].split(); print('%08x  %s  Attribut %s%s Zugriff %s%s Seite %s' % (a, r, *w[:5]))
