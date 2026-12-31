from base import *
m = mk('fire','main')
import re
pat = sys.argv[1] if len(sys.argv) > 1 else '.'
for n, h in sorted(m._imp.items(), key=lambda x: x[1]):
    if re.search(pat, n): print('%x %s' % (h - 16, n))
