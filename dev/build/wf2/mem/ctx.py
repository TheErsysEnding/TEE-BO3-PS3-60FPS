"""ctx.py file.txt from-to ..: compact print of a disassembled SPE program"""
import sys, re
sys.stdout.reconfigure(encoding='utf8', errors='replace')
L = {}
for l in open(sys.argv[1], encoding='utf8', errors='replace'):
    m = re.match(r'\s*([0-9a-f]+):\t(?:[0-9a-f]{2} ){4}\t(\S+)\s*(.*?)\s*(?:#.*)?$', l)
    if m: L[int(m[1], 16)] = m[2] + ' ' + m[3].replace('\t', '')
for r in sys.argv[2:]:
    a, b = [int(x, 16) for x in r.split('-')]; o = []
    for x in range(a, b, 4): o.append('%x: %s' % (x, L.get(x, '?')))
    print('--', r)
    for i in range(0, len(o), 6): print('   '.join('%-28s' % q for q in o[i:i + 6]))
