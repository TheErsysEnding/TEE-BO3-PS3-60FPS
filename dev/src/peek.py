"""Reads memory of the running game through webMAN's PS3MAPI server (read only). peek.py ip outdir"""
import socket, sys, re, time, struct, json, os
class Api:
    def __init__(s, ip):
        s.ip = ip; s.s = socket.create_connection((ip, 7887), 6); s.s.settimeout(8); s.f = s.s.makefile('rb'); s.hello = [s.line(), s.line()]
    def line(s): return s.f.readline().decode('latin-1').strip()
    def c(s, x): s.s.sendall((x + '\r\n').encode()); return s.line()
    def pids(s):
        r = s.c('PROCESS GETALLPID'); return [(int(p), s.c('PROCESS GETNAME ' + p.strip())) for p in (r.split(' ', 1) + [''])[1].split('|') if p.strip().isdigit() and int(p)]
    def get(s, pid, addr, n):
        s.c('TYPE I'); r = s.c('PASV'); m = re.search(r'\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\)', r)
        if not m: raise IOError(r)
        d = socket.create_connection((s.ip, int(m[5])*256 + int(m[6])), 6); d.settimeout(8)
        r = s.c('MEMORY GET %d %016X %d' % (pid, addr, n)); b = b''
        if r.startswith('1'):
            while len(b) < n:
                x = d.recv(65536)
                if not x: break
                b += x
        d.close()
        if r.startswith('1'): r = s.line()
        if len(b) != n: raise IOError('%s, %d of %d bytes' % (r, len(b), n))
        return b
    def close(s): s.c('DISCONNECT'); s.s.close()
if __name__ == '__main__':
    a = Api(sys.argv[1]); print(a.hello); P = a.pids(); print(['%08x %s' % p for p in P]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    pid = [p for p, n in P if 'EBOOT' in n or 'BLES' in n or p == 0x1040200]
    if not pid: a.close(); sys.exit('game process not found')
    R = [('crt', 0x7c80a0, 0x100), ('cave', 0xdc3700, 0x100), ('jobs', 0xe46480, 0x300), ('mods', 0xdeda00, 0x40), ('threads', 0x246cd30, 0x80), ('dv', 0x2167a20, 4), ('recs1', 0x2c90e40, 387*64), ('recs2', 0x2c90e40, 387*64)]
    for n, ad, ln in R:
        if n == 'recs2': time.sleep(3)
        try: b = a.get(pid[0], ad, ln); open(out + '/' + n + '.bin', 'wb').write(b); print(n, len(b), b[:32].hex(' ', 4))
        except Exception as x: print(n, 'FEHLER', x)
        time.sleep(.3)
    a.close()
