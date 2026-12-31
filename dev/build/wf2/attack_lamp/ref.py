"""ref.py N ... : places in the program (build/dis12.txt) that use the number N (decimal or 0x..) as immediate, with the function they are in"""
import sys, re, bisect
sys.stdout.reconfigure(encoding='utf8', errors='replace')
T = open('@BO3@/build/dis12.txt', encoding='latin1').read()
want = [int(x, 0) for x in sys.argv[1:]]
pat = {n: re.compile(r'^\s*([0-9a-f]+):\s+(\S+)\s+([^\n#]*(?:,|^)%d(?:\(r\d+\))?)\s*$' % n, re.M) for n in want}
st = [int(m[1], 16) for m in re.finditer(r'^\s*([0-9a-f]+):\s+stdu\s+r1,-', T, re.M)]
for n, p in pat.items():
    L = []
    for m in p.finditer(T):
        a = int(m[1], 16); i = bisect.bisect_right(st, a) - 1; L.append('%x(%x) %s %s' % (a, st[i] if i >= 0 else 0, m[2], m[3].strip()))
    print('== %d = %x: %d places' % (n, n, len(L)))
    for x in L[:150]: print('   ', x)
