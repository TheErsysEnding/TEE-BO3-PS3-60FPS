"""partlive.py config.json [upload]: puts finished parts (assembler or C) into the RUNNING game and prepares switch files for the plugin command "words n".
config: {"at": "d17800", "work": "2c96600", "parts": {name: {"files": [...], "defs": {"MSETSW": "work+0"}, "zero": 128, "places": [["953c50", "419d0044", "b ms_zero"], ...]}}, "variants": {"0": [], "1": ["mset"], ...}}
Every switch file holds ALL places (new words of its own parts, old words of the others), so any order is possible. Old words are checked against the installed file (BUILD).
Without "upload" everything is only built and checked. Parts with a switch word of their own are switched with "w32 address value" (addresses are printed)."""
import sys, json, struct, io, os, re, subprocess; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout']; A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'; O = (os.path.dirname(os.path.abspath(A[0])).replace(os.sep, '/') if A else '@BO3@/build/live') + '/'; ELF = '@BO3@/build/%s.elf' % os.environ['BUILD']; E = open(ELF, 'rb').read()
S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(5)]
def old(a):
    for t, fl, o, v, p, fs, ms, al in S:
        if t == 1 and v <= a < v + fs: return struct.unpack_from('>I', E, o + a - v)[0]
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout[:3000] + r.stderr[:3000]
    if r.stderr.strip() and '_start; not setting' not in r.stderr: print(r.stderr[:1500])
    return r.stdout
def build(name, files, defs, at):
    ob, T = [], {}
    for p in files:
        p = p if ':' in p else '@BO3@/' + p; o = O + name + '_' + os.path.basename(p) + '.o'; ob.append(o); s = open(p, encoding='utf8').read()
        if p.endswith('.S'):
            T.update({'a' + k: int(k, 16) for k in re.findall(r'\ba([0-9a-f]{5,7})\b', s)}); run(BIN + 'gcc.exe', '-c', '-x', 'assembler', '-mcpu=cell', '-maltivec', *['-Wa,--defsym,%s=%d' % (k, v) for k, v in defs.items()], '-o', o, p)
        else: T.update({'a' + k: int(k, 16) for k in re.findall(r'\ba([0-9a-f]{5,7})\b', s)}); run(BIN + 'gcc.exe', '-c', '-O2', '-fno-builtin', '-fno-strict-aliasing', '-fno-jump-tables', '-mcpu=cell', '-Wall', *['-D%s=%d' % (k, v) for k, v in defs.items()], '-o', o, p)
    e = O + name; run(BIN + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '-e', '_start', '-Ttext', hex(at), *[x for k, v in T.items() for x in ('--defsym', '%s=%#x' % (k, v))], '-o', e + '.elf', *ob); run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', e + '.elf', e + '.bin')
    for l in run(BIN + 'objdump.exe', '-h', e + '.elf').splitlines():
        q = l.split(); assert not (len(q) > 3 and q[0].isdigit() and q[1].split('.')[1] in ('toc', 'rodata', 'data', 'bss', 'sdata', 'got') and int(q[2], 16)), 'constants outside the code: ' + l
    b = open(e + '.bin', 'rb').read(); return b + bytes(-len(b) % 4), {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', e + '.elf').splitlines() if len(l.split()) == 3}
def word(a, new, sym):
    if re.fullmatch(r'[0-9a-f]{8}', new): return int(new, 16)
    op, t = new.split()[0], new.split()[-1]; t = sym[t] if t in sym else int(t.lstrip('a'), 16); d = t - a
    if op in ('b', 'bl'): assert -0x2000000 <= d < 0x2000000 and d % 4 == 0; return 0x48000000 | d & 0x3fffffc | (op == 'bl')
    if re.fullmatch(r'(ha|lo):[0-9a-f]{4}', op): return int(op[3:], 16) << 16 | ((t + 0x8000 >> 16) if op[:2] == 'ha' else t) & 0xffff      # "ha:3ce0 name" / "lo:30e7 name": the two halves of the address of a symbol in lis / addic
    if re.fullmatch(r'spu(hi|lo):[0-9a-f]{8}', op): return int(op[6:], 16) | (t >> 16 if op[3:5] == 'hi' else t & 0xffff) << 7      # the same for the SPE instructions ilhu / iohl (16 bit value in the bits 9 to 24)
    raise ValueError(new)
AT = {}
def make(C):
    at, wk = int(C['at'], 16), int(C['work'], 16); B, P, info = [], {}, {}
    for n, p in C['parts'].items():
        if p.get('zero'): info[n] = {'work': '%x' % wk}
        defs = {k: (wk + int(v.split('+')[1], 0) if isinstance(v, str) and v.startswith('work') else int(v, 0) if isinstance(v, str) else v) for k, v in p.get('defs', {}).items()}
        if 'stubs' in p: J = json.load(open('@BO3@/build/hs_%s.json' % p['stubs'])); b, a0, sym = bytes.fromhex(J['stubs'][1]), int(J['stubs'][0], 16), {}; B.append((a0, b)); P[n] = [(int(x, 16), int(y, 16), int(z, 16)) for (x, y), (_, z) in zip(J['off'], J['on'])]
        else:
            b, sym = build(n, p['files'], defs, at); print('%-10s %5d Byte bei %x%s  %s' % (n, len(b), at, ', Arbeitsspeicher %x' % wk if p.get('zero') else '', {k: '%x' % v for k, v in sym.items() if at <= v < at + len(b) and k.isidentifier()})); B.append((at, b)); AT[n] = at; at = at + len(b) + 63 & ~63
            if p.get('zero'):
                z = bytearray(p['zero'] + 3 & ~3)
                for k, v in (p.get('final', {}) if C.get('final') else {}).items():      # "final": true at the top: switches in the work memory start with the value of the fixed version
                    if k in defs and wk <= defs[k] < wk + len(z): struct.pack_into('>I', z, defs[k] - wk, int(str(v), 0))
                B.append((wk, bytes(z))); wk = wk + p['zero'] + 127 & ~127
            P[n] = [(int(a, 16), int(o, 16), word(int(a, 16), w, sym)) for a, o, w in p['places']]
        for a, o, w in P[n]: assert old(a) == o, '%s: at %x stands %08x instead of %08x' % (n, a, old(a) or 0, o)
    al = [a for v in P.values() for a, _, _ in v]; assert len(al) == len(set(al)), 'two parts change the same word: %s' % ['%x' % a for a in set(al) if al.count(a) > 1]
    assert at <= 0xd65600 or at >= 0xd65680; assert wk <= 0x2c9eb00 or int(C['work'], 16) >= 0x2c9ed00 and wk <= 0x2ca0000      # 2c9ec00..2c9ed00 belongs to give.py
    JF = '@BO3@/build/%s.json' % os.environ['BUILD']
    if os.path.exists(JF):                                                       # the measuring tool of this build keeps its records and the addresses of its functions behind the work memory: overwritten = the game stops (2026-12-31, 01:49)
        J = json.load(open(JF)); num = lambda x: int(x, 0) if isinstance(x, str) else x; lo, hi = num(J['recs']), max(num(J['recs']) + 64 * num(J['sites']), num(J.get('cbw', 0)) + 64)
        for a, b in B: assert a + len(b) <= lo or a >= hi, 'the memory %x..%x belongs to the measuring tool (%x..%x), free work memory begins at %x' % (a, a + len(b), lo, hi, hi + 127 & ~127)
    if 'bo3zmt' in os.environ['BUILD']:                                          # version 20 builds: a part may only lie where the file has nothing (the final layout, for example zmt34m, still has SPE programs of the game at d46280..dc3600)
        for a, b in B:
            if a < 0xdc3600: bad = [x for x in range(a & ~3, a + len(b), 4) if old(x) not in (0x7fe00008, 0)]; assert not bad, 'NOT FREE in %s: %d words from %x on' % (os.environ['BUILD'], len(bad), bad[0])
    V = {k: [(a, w if n in v else o) for n in P for a, o, w in P[n]] for k, v in C['variants'].items()}; return B, V, info
if __name__ == '__main__':
    C = json.load(open(A[0])); B, V, info = make(C); print({k: (len(v), 'Worte') for k, v in V.items()}, info)
    if A[1:] == ['upload']:
        NF = '@BO3@/build/live/names.json'; NM = json.load(open(NF)) if os.path.exists(NF) else {}; code = [(a, b) for a, b in B if a < 0xdc3600]; NM = {k: v for k, v in NM.items() if not any(a <= int(k, 16) < a + len(b) for a, b in code)}      # names for the profiles (prof.py)
        for n, a in AT.items(): NM['%x' % a] = 'L:' + n
        json.dump(NM, open(NF, 'w', newline='\n'), indent=1)
        from ps3 import *; import ldfile; f = ftp(); print(ldfile.load(f, B).strip()[-90:])
        for k, v in V.items(): d = b''.join(struct.pack('>2I', a, w) for a, w in sorted(v)); q = T + 'tee_words%s.bin' % (k if int(k) < 10 else chr(87 + int(k))); f.storbinary('STOR ' + q, io.BytesIO(d)); assert f.size(q) == len(d)
        f.quit(); print('geladen, Schalter', list(V))
