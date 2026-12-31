"""spd.py file.txt from-to ...: compact print of a disassembled SPE program, 4 per line, with branch targets relative"""
import sys, re
sys.stdout.reconfigure(encoding='utf8', errors='replace')
L = {}
for l in open(sys.argv[1], encoding='utf8', errors='replace'):
    m = re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*$', l)
    if m: L[int(m[1], 16)] = m[2] + ' ' + re.sub(r'\s*#.*', '', m[3]).replace('\t', '')
n = 4
for r in sys.argv[2:]:
    a, b = [int(x, 16) for x in r.split('-')]; o = []
    for x in range(a, b, 4): o.append('%x: %s' % (x, L.get(x, '?')))
    print('--', r)
    for i in range(0, len(o), n): print(' '.join('%-33s' % q for q in o[i:i + n]).rstrip())
