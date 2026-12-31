"""restart.py: restarts the BO3 console after a hang (webMAN /restart.ps3) and waits until it is back in the XMB. Asks rarely, one connection at a time."""
import sys, time, socket; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import ps3; from ps3 import *
H = ps3.IP
def up():
    s = socket.socket(); s.settimeout(3)
    try: s.connect((H, 80)); return True
    except OSError: return False
    finally: s.close()
try: web('/restart.ps3')
except Exception as e: print('Antwort beim Neustart:', type(e).__name__)
t = time.time(); time.sleep(30); down = False
while time.time() - t < 150:
    if up():
        time.sleep(30); st = state(); print('wieder da nach %d s:' % (time.time() - t), st[:80].replace('\n', ' '))
        if '(XMB)' in st: sys.exit(0)
    time.sleep(12)
print('Konsole kommt nicht ins XMB: xmbshot() ansehen (Dateisystem-Pruefung = X), sonst Startmodus lesen: tm/bootmode.exe <IP> read'); sys.exit(1)
