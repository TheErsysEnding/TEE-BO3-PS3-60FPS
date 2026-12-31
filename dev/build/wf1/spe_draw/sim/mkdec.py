"""Decoder table of the SPE instructions out of the disassembler's text (all job programs): mnemonic -> fixed bits.  Writes sim/spudec.h"""
import subprocess, re, collections, glob, os
O = '@SDK@/cell/host-win32/spu/bin/spu-lv2-objdump.exe'; D = '@BO3@/build/wf1/spe_draw/'
RRR = set('mpya selb shufb fma fnms fms'.split()); TA = set('csflt cuflt cflts cfltu'.split())
RI16 = set('il ilh ilhu iohl fsmbi lqa lqr stqa stqr br bra brsl brasl brz brnz brhz brhnz'.split()); RI18 = {'ila', 'hbra', 'hbrr'}
RI10 = set('ai ahi sfi sfhi andi andhi andbi ori orhi orbi xori xorhi xorbi ceqi ceqhi ceqbi cgti cgthi cgtbi clgti clgthi clgtbi lqd stqd mpyi mpyui heqi hgti hlgti'.split())
def ln(m): return 4 if m in RRR else 10 if m in TA else 9 if m in RI16 else 7 if m in RI18 else 8 if m in RI10 else 11
T = collections.defaultdict(set); n = 0
F = sorted(glob.glob(D + 'spedec/*.bin'))
for f in F:
    t = subprocess.run([O, '-D', '-b', 'binary', '-m', 'spu', '--adjust-vma=0x4000', os.path.basename(f)], cwd=D + 'spedec', capture_output=True, text=True).stdout
    for l in t.splitlines():
        m = re.match(r'\s*[0-9a-f]+:\t((?:[0-9a-f]{2} ){4})\t(\S+)', l)
        if not m or m[2].startswith('.'): continue
        w = int(m[1].replace(' ', ''), 16); T[m[2]].add(w >> 32 - ln(m[2])); n += 1
bad = {m: s for m, s in T.items() if len(s) != 1}; print(n, 'instructions', len(T), 'kinds; not unique:', bad)
S = {}
for m, s in T.items():
    for x in s: S.setdefault((ln(m), x), []).append(m)
print('double', {k: v for k, v in S.items() if len(v) > 1})
names = sorted(T); g = open(D + 'sim/spudec.h', 'w', newline='\n')
g.write('enum { I_bad, ' + ', '.join('I_' + m for m in names) + ', I_n };\nstatic const char *const iname[] = { "?", ' + ', '.join('"%s"' % m for m in names) + ' };\n')
g.write('static const struct { unsigned char len; unsigned short op, id; } idec[] = {\n' + ''.join(' {%d, 0x%x, I_%s},\n' % (l, x, v[0]) for (l, x), v in sorted(S.items())) + '};\n'); g.close()
