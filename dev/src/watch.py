"""Watches the local log copy for a change against the steady scene. watch.py log t0 seconds base_fps"""
import subprocess, sys, time, re
log, t0, secs, base = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); end = time.time() + secs; hit = 0
while time.time() < end:
    s = open(log, encoding='latin1').read()
    v = [(int(a), float(b)) for a, b in re.findall(r'=== t=(\d+)s\s+FPS\s+([\d.]+)', s) if int(a) > t0]
    n = [x for x in v if abs(x[1] - base) > 1.0]
    if len(n) >= 4: print('Aenderung ab t=%d' % n[0][0]); break
    time.sleep(4)
print(v[-8:])
