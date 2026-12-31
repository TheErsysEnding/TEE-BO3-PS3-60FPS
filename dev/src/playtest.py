"""playtest.py start | look [n pause] | press button [n pause] : test of a version WITHOUT the measuring tool. Starts from the disc icon like autorun.py,
buttons over webMAN's pad, everything else only reads memory over webMAN's memory page (one request after the other, slowly)."""
import sys, time, struct; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import re, http.client, ps3; from ps3 import *
def raw(path):
    pause(1.2); c = http.client.HTTPConnection(ps3.IP, 80, timeout=25); c.request('GET', path); x = c.getresponse().read(200000).decode('latin1'); c.close(); return x
class Api:                                                                 # memory page of webMAN, 256 bytes at a time, read only
    def pids(s): return [(int(p, 16), n) for p, n in re.findall(r'>([0-9A-Fa-f]{8})_(main_EBOOT[^<]*)<', raw('/getmem.ps3mapi'))]
    def get(s, pid, addr, n):
        h = raw('/getmem.ps3mapi?proc=0x%08x&addr=0x%08X&len=%d' % (pid, addr, max(n, 16))); m = max(re.findall(r'[0-9A-F]{8,}', h), key=len); b = bytes.fromhex(m[:2 * n]) if len(m) >= 32 else b''   # shorter ones are process ids
        if len(b) != n: raise IOError('%d of %d' % (len(b), n))
        return b
    def close(s): pass
say = lambda *a: print(time.strftime('%T'), *a)
HOOK = (0x18528, 0x1875c, 0x19430, 0x6296b8, 0x4ace7c, 0x58c8f4, 0x433828, 0x5f4288, 0x3d3414, 0x985658, 0x5ee854, 0x119334, 0x118e54, 0xbe8af0, 0xbe9120, 0xbedf80, 0xdc8404, 0xdc8418)
def look(n=2, wait=2.0, hooks=False):
    """reads the state of the running game; r = list of (poll time stamp, level time, client, health, position)"""
    time.sleep(1); a = Api(); r = []
    try:
        P = [p for p, m in a.pids() if 'EBOOT' in m or 'BLES' in m]
        if not P: say('kein Spielprozess'); return r
        g = lambda ad, k=1: struct.unpack('>%dI' % k, a.get(P[0], ad, 4 * k))
        if hooks:
            new = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(0xe00000); d = [h for h in HOOK if g(h)[0] != struct.unpack_from('>I', new, h - 0x10000)[0]]; say('Stellen im Speicher wie in der Datei:', 'ja' if not d else 'NEIN %s' % [hex(x) for x in d]); q = a.get(P[0], 0x2c96100, 256) + a.get(P[0], 0x2c96200, 256); say('Tabelle des Kürzers: %d Vorlagen lohnen sich, %d nicht' % (q.count(1), q.count(2)))
        for i in range(n):
            if i: time.sleep(wait)
            w = g(0x2c96040, 8); t = g(0x1744a00 + 2412)[0]; c = g(0x17bb2e8 + 468)[0]; h = g(0x17bb2e8 + 540)[0]; o = struct.unpack('>3f', a.get(P[0], 0x17bb2e8 + 432, 12)); r.append((w, t, c, h, o))
            say('Abfrage-Merker', ' '.join('%08x' % x for x in w[:6]), '| Levelzeit %d ms, Spieler %08x, Gesundheit %08x, Ort %d %d %d' % (t, c, h, *o))
    finally: a.close()
    return r
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'start':
        from autorun import like
        if '(XMB)' not in state(): say('nicht im XMB, nichts gemacht'); sys.exit(1)
        time.sleep(12); xmbshot('auto_xmb'); c = like('auto_xmb.png', 'xmb_start.png', (205, 205, 365, 300)); say('Disc-Symbol passt zu %.2f' % c)
        if c < .9: say('Auswahl steht nicht auf BO3, nichts gemacht'); sys.exit(1)
        time.sleep(4); web('/pad.ps3?cross'); time.sleep(2); web('/pad.ps3?off'); time.sleep(35); s = state(); say(s[:60])
        if '(XMB)' in s: say('Spiel startet nicht', xmbshot('auto_fehl')); sys.exit(1)
    if A[0] == 'hooks': look(2, 2, True)
    if A[0] == 'look': look(int(A[1]) if len(A) > 1 else 2, float(A[2]) if len(A) > 2 else 2.0)
    if A[0] == 'press':
        web('/pad.ps3?' + A[1]); time.sleep(3); look(int(A[2]) if len(A) > 2 else 1, float(A[3]) if len(A) > 3 else 2.0)
