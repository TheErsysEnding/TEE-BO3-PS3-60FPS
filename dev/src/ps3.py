"""Slow, careful access to the BO3 test console: one connection at a time, pauses between requests.
ps3.py <address>: looks at names only (game folders and my own test files, which are on no other console); when it is the BO3 console, the address is kept for all tools (build/konsole.txt)"""
import ftplib, http.client, hashlib, time, sys, re, os
KEEP = '@BO3@/build/konsole.txt'; IP = open(KEEP).read().strip() if os.path.exists(KEEP) else ''; T = '/dev_hdd0/tmp/'; _last = [0]
NEED, NOT = ('BLES02166', 'BLES01719', 'tee_bo3_auto.sprx', 'tee_auto_start.txt'), ('TEEBENCH1', 'TEEV00001')      # on this console / only on the .161
if not IP and os.path.basename(sys.argv[0]) != 'ps3.py': sys.exit('Konsole noch nicht geprueft: python ps3.py <IP>')
def check(ip):
    f = ftplib.FTP(); f.connect(ip, 21, timeout=15); f.login('anonymous', 'a@b'); L = []; f.retrlines('LIST /dev_hdd0/game', L.append); f.retrlines('LIST /dev_hdd0/tmp', L.append); f.quit()
    n = {x.split()[-1] for x in L if x.split()}; miss, other = [x for x in NEED if x not in n], [x for x in NOT if x in n]
    if miss or other: print('NICHT die BO3-Konsole: es fehlt', miss, 'dafuer da', other); return False
    open(KEEP, 'w', newline='\n').write(ip); print('BO3-Konsole bestaetigt:', ip); return True
def pause(s=1.5):
    d = _last[0] + s - time.time(); d > 0 and time.sleep(d); _last[0] = time.time()
def ftp():
    pause(); f = ftplib.FTP(); f.connect(IP, 21, timeout=25); f.login('anonymous', 'a@b'); f.voidcmd('TYPE I'); return f
def again(f):
    """the console closes a connection that was silent for about 20 s: open it once more, slowly"""
    try: f.close()
    except Exception: pass
    pause(3); f.__init__(); f.connect(IP, 21, timeout=25); f.login('anonymous', 'a@b'); f.voidcmd('TYPE I')
def get(f, p, tries=2):
    b = []
    if p.endswith('/tee_dump.bin') and tries == 2:            # big files: since 2026-12-30 11:08 webMAN's FTP stops after 512 KB (closed or 451), over HTTP they arrive complete. Never both at once
        try: f.quit()
        except Exception: pass
        d = httpget(p); again(f)
        if d: return d
    try: f.retrbinary('RETR ' + p, b.append, 65536)
    except (EOFError, ConnectionError, TimeoutError, ftplib.error_temp) as x:
        if not tries: raise
        again(f); return get(f, p, tries - 1)
    except ftplib.error_perm as x:
        if str(x).startswith('550'): return None
        raise
    return b''.join(b)
def httpget(p):
    """file over HTTP; None if it did not arrive complete"""
    pause(3)
    try:
        c = http.client.HTTPConnection(IP, 80, timeout=25); c.request('GET', p); r = c.getresponse(); n = int(r.getheader('Content-Length') or 0); b = r.read(n) if r.status == 200 and n else b''; c.close(); return b if len(b) == n and n else None
    except Exception: return None
def put(f, local, remote):
    d = open(local, 'rb').read() if isinstance(local, str) else local
    import io; f.storbinary('STOR ' + remote, io.BytesIO(d), 65536); return len(d)
def ls(f, d):
    L = []; f.retrlines('LIST ' + d, L.append); f.voidcmd('TYPE I'); return L
def web(path, t=25):
    pause(3); c = http.client.HTTPConnection(IP, 80, timeout=t); c.request('GET', path); r = c.getresponse(); b = r.read(200000); c.close()
    x = re.sub(r'\s+', ' ', re.sub(r'<(script|style).*?</\1>|<[^>]+>', ' ', b.decode('latin1'), flags=re.S))
    return r.status, re.sub(r'(PSID|IDPS|MAC Addr).*', '[Kennungen ausgeblendet]', x)      # never print console ids
def state():
    s, x = web('/cpursx.ps3'); m = re.search(r'MEM: .{0,80}', x); return m.group() if m else x[:200]
def xmbshot(name):
    """screen of the XMB as PNG in logs/shots"""
    from PIL import Image; import io, os
    p = T + 'tee_xmb.bmp'; web('/xmb.ps3$screenshot' + p); time.sleep(3)
    import ftplib
    f = ftp()
    try: d = get(f, p)
    except ftplib.error_temp: time.sleep(5); d = get(f, p)      # 451: the picture was still being written
    f.quit(); os.makedirs('@BO3@/logs/shots', exist_ok=True)
    if not d: return 'kein Bild'
    im = Image.open(io.BytesIO(d)).convert('RGB'); im.thumbnail((960, 540)); o = '@BO3@/logs/shots/%s.png' % name; im.save(o); return o
if __name__ == '__main__': sys.exit(0 if check(sys.argv[1]) else 1)
