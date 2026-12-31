"""Page size of the memory the game uses (sys_memory_get_page_attribute, call 351): pages.py addr addr ..."""
import sys, re; sys.path.insert(0, '@BO3@/src'); from remote import send; from ps3 import *
A = [int(x, 16) for x in sys.argv[1:]]; f = ftp(); c = ''
for a in A: c += 'w32 32a80110 0; sys 351 %x 32a80100; r32 32a80100 6; ' % a
o = send(f, c, 40, 4); f.quit(); L = [l for l in o.split('\n') if l.startswith(('sys', '32a801'))]
for a, r, m in zip(A, L[::2], L[1::2]): w = m.split(': ')[1].split(); print('%08x  %s  Attribut %s%s Zugriff %s%s Seite %s' % (a, r, *w[:5]))
