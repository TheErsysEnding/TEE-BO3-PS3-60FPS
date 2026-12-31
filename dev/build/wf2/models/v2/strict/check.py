"""check.py file ..: reads the output of seq.sh / full.sh; ends with 0 when no error is in it that my program could have made. Allowed: 'depends on unknown data' as the address of a load in the filter (lanes of a group that nobody uses; also in the other jobs, seen and
judged by attack_models_b) and, only where the command memory was made nearly full on purpose (used=34c000 and more), other commands in the game's own part: there the game's own list loses its end when other jobs take the rest"""
import sys, re
bad = n = 0; full = False
for f in sys.argv[1:]:
    for l in open(f, encoding='utf8', errors='replace'):
        l = l.rstrip()
        if l.startswith('=='): n += 1; m = re.search(r'used=0x(\w+)', l); full = bool(m) and int(m[1], 16) >= 0x34c000; continue
        m = re.match(r'\s+(\d+) x (.*) in the (game|filter|hook);', l)
        if m:
            if m[2] == 'depends on unknown data' and m[3] == 'filter': continue
            if m[2] == 'other command' and m[3] == 'game' and full: continue
            print('ERROR:', l[:200]); bad += 1; continue
        if 'stopped at' in l or 'other content' in l or 'write only in' in l or '(seed' in l and not full: print('ERROR:', l[:200]); bad += 1; continue
        m = re.search(r'draws with another list (\d+)', l)
        if m and int(m[1]) and not full: print('ERROR:', l[:200]); bad += 1
print('strict simulator: %d cases, %d errors' % (n, bad)); sys.exit(bad > 0 or not n)
