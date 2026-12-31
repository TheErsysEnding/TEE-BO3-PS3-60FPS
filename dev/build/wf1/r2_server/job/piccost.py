"""piccost.py config snap sets..: cycles of the model for the whole picture of the main thread with real queues (see pic.py) and for a whole server frame, per switch set; differences to set 0"""
import sys; CFG, SN = sys.argv[1:3]; MYS = sys.argv[3:]
PIC = open('@BO3@/build/wf1/leaf_sys/pic.py', encoding='utf8').read(); sys.argv = ['x', CFG, SN, '0']; PA = PIC.index('for k in ('); exec(PIC[:PA])
body = PIC[PA:PIC.index('t = time.time(); r = run(m')].split('\n', 1)[1]; body = 'if 1:\n' + body.rstrip().rsplit(chr(10), 1)[0] + chr(10)
B0 = {}
for who in ('main', 'server'):
    for k in ['0'] + MYS:
        if who == 'main': exec(body)
        else: m = machine1('server', k)
        m.option('mode', 2); m.costs('game'); m.keep(); r = run(m, who, 10 ** 9); us = r.cyc / 3200; B0.setdefault(who, (us, r.n)); print('%s %s set %s: %s %d instructions (%+d), %.0f us (%+.0f us)' % (SN, who, k, 'ok' if r.ok else m.where(r)[:80], r.n, r.n - B0[who][1], us, us - B0[who][0]), flush=True); m.close()
