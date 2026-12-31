"""logrot.py: are the logs of the last two starts still there (tee_bo3_auto_1.txt / _2.txt)? Lists only my own files in /dev_hdd0/tmp and shows the first lines of the last start"""
import sys, re; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
import ps3
f = ps3.ftp()
try:
    for l in ps3.ls(f, '/dev_hdd0/tmp'):
        if 'tee_bo3' in str(l): print(l)
    b = ps3.get(f, '/dev_hdd0/tmp/tee_bo3_auto_1.txt')
    print('last start:', len(b), 'bytes'); print(b[:600].decode('latin1'))
finally:
    try: f.quit()
    except Exception: pass
