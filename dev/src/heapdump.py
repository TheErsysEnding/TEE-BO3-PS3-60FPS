"""Copy a range of the running game's memory to the PC: heapdump.py from size (hex) -> build/heap/<from>.bin (stays local, contains game data)"""
import sys, time; sys.path.insert(0, '@BO3@/src')
from remote import send; from ps3 import ftp, get, T
if __name__ == '__main__':
    a, n = int(sys.argv[1], 16), int(sys.argv[2], 16); f = ftp(); print(send(f, 'dump %x %x' % (a, n), 60, 4).strip().splitlines()[-2:]); time.sleep(1); t = time.time(); d = get(f, T + 'tee_dump.bin'); f.quit()
    open('@BO3@/build/heap/%x.bin' % a, 'wb').write(d); print('%x' % a, len(d), 'Byte, %.0f s' % (time.time() - t), 'soll', n)
