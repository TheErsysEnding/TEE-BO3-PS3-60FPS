"""makes spuops.h (tables for the interpreter) out of spuisa.py"""
from spuisa import *
O = ['bad'] + sorted(OPC); F = ['BAD', 'RRR', 'RI18', 'RI10', 'RI16', 'RI8', 'RI7', 'RR', 'R1', 'SP']; T = [0] * 2048
for p in range(2048):
    for t, n in ((RRR, 4), (RI18, 7), (RI10, 8), (RI16, 9), (RI8, 10), (RI7, 11), (RR, 11), (R1, 11), (SP, 11)):
        k = p >> (11 - n)
        if k in t: T[p] = O.index(t[k]); break
with open('spuops.h', 'w', newline='\n') as g:
    g.write('/* made by mkops.py */\nenum { %s };\n' % ', '.join('I_' + o for o in O)); g.write('static const char *const iname[] = { %s };\n' % ', '.join('"%s"' % o for o in O))
    g.write('enum { %s };\n' % ', '.join('F_' + f for f in F)); g.write('static const unsigned char ifmt[] = { %s };\n' % ', '.join(str(F.index(OPC[o][1]) if o in OPC else 0) for o in O))
    g.write('static const unsigned char ipipe[] = { %s };\n' % ', '.join(str(PL[o][0]) if o in PL else '0' for o in O)); g.write('static const unsigned char ilat[] = { %s };\n' % ', '.join(str(PL[o][1]) if o in PL else '1' for o in O))
    g.write('static const unsigned char iop[2048] = { %s };\n' % ', '.join(map(str, T)))
print(len(O), 'kinds')
