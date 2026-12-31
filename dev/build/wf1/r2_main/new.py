"""new.py from to: disassembly of the newest build (zm_t35s) with symbols of the parts; own decoder via objdump on a raw cut (WSL)"""
import sys, os, struct, subprocess, json, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
ELF = os.environ.get('ELF', '@BO3@/build/patch/zm_t35s.elf')
_f = open(ELF, 'rb').read(); _h = struct.unpack_from('>Q', _f, 32)[0]; PH = [struct.unpack_from('>IIQQQQQQ', _f, _h + 56 * i) for i in range(3)]
def rd(a, n):
    for p in PH:
        if p[3] <= a < p[3] + p[5]: o = a - p[3] + p[2]; return _f[o:o + n]
    return b''
def syms():
    J = json.load(open(ELF[:-4] + '.parts.json')); S = {}
    for k, q in J['parts'].items():
        for n, v in (q.get('sym') or {}).items():
            v = int(v, 16) if isinstance(v, str) else v
            if not n.startswith('.L'): S.setdefault(v, k + ':' + n)
    try:
        J = json.load(open('@BO3@/build/patch/zm_all10.patch.json'))
        for n, v in J['sym'].items():
            if J['cave'] <= v < J['cave'] + J['len'] and '\x02' not in n and '\x01' not in n: S.setdefault(v, 'eigen:' + n)
    except Exception as e: print(e)
    return S
def dis(lo, hi):
    d = '@BO3@/build/wf1/r2_main/tmp_%d.bin' % os.getpid(); open(d, 'wb').write(rd(lo, hi - lo))
    r = subprocess.run(['wsl', '-e', 'sh', '-c', '/usr/local/ps3dev/ppu/bin/ppu-objdump -D -b binary -m powerpc:common64 -M cell -EB --adjust-vma=0x%x %s' % (lo, d.replace('C:/', '/mnt/c/'))], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace').stdout; os.remove(d); D = {}
    for l in r.splitlines():
        q = l.split('\t')
        if len(q) >= 3 and q[0].strip().endswith(':'): D[int(q[0].strip()[:-1], 16)] = ' '.join(q[2:])
    return D
if __name__ == '__main__':
    S = syms()
    for lo, hi in zip(sys.argv[1::2], sys.argv[2::2]):
        lo, hi = int(lo, 16), int(hi, 16); D = dis(lo, hi)
        for a in range(lo, hi, 4):
            if a in S: print(S[a] + ':')
            t = D.get(a, ''); g = re.search(r'0x([0-9a-f]+)$', t); n = S.get(int(g[1], 16)) if g else None
            print(' %x  %08x  %s%s' % (a, struct.unpack('>I', rd(a, 4))[0], t, '   <%s>' % n if n else ''))
