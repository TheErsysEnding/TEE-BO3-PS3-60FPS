"""qcheck.py elf from [to]: checks the lines of logs/queue.txt before they run: the FIRST variant of every stepts / statab / picab call must hold exactly the words that stand in the build
(code addr word ...: compared with the ELF; words of loaded test parts beyond the program are only listed); every part.json and python file named must exist"""
import sys, re, struct, os; sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
A = sys.argv[1:]; E = Elf(A[0]); a, b = int(A[1]), int(A[2]) if len(A) > 2 else 10 ** 6; L = open('@BO3@/logs/queue.txt', encoding='utf8').read().split('\n')
def u(x):
    try: return E.u(x)
    except TypeError: return None
bad = 0
for n in range(a, min(b, len(L)) + 1):
    s = L[n - 1]
    for q in re.findall(r'(?:stepts|statab|picab|pausab|benchab)\.py((?: +(?:"[^"]*"|[^";&|]\S*))*)', s):
        V = re.findall(r'"([^"]*)"', q)
        if not V: continue
        for m in re.finditer(r'code ([0-9a-f]+)((?: [0-9a-f]+)+)', V[0]):
            ad = int(m[1], 16)
            for i, w in enumerate(m[2].split()):
                x = u(ad + 4 * i)
                if x is None: print('%d: %x outside of the program (variant %s)' % (n, ad + 4 * i, V[0][:20])); continue
                if x == 0x7fe00008: continue                                       # free room, a part is loaded there first
                if x != int(w, 16): bad += 1; print('%d: WORD %x is %08x in the build, the line says %s (%s)' % (n, ad + 4 * i, x, w, V[0][:40]))
    for f in re.findall(r'(?:\.\./|C:/)[\w./-]+\.(?:json|py|pkl)', s):
        p = f if f[1] == ':' else os.path.normpath('@BO3@/src/' + f)
        if not os.path.exists(p): bad += 1; print('%d: MISSING %s' % (n, f))
print('lines %d..%d: %s' % (a, min(b, len(L)), 'ALL RIGHT' if not bad else '%d mistakes' % bad))
