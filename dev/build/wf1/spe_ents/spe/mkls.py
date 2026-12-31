"""mkls.py name: takes an SPE program out of the original (spe_lib/programs.json) and writes name.bin + name.s ("addr: text # target") here"""
import sys, subprocess, re; sys.path.insert(0, '@BO3@/build/wf1/spe_lib'); import linecache as L
O = '@BO3@/build/wf1/spe_ents/spe/'
for n in sys.argv[1:]:
    b = L.program(n); open(O + n + '.bin', 'wb').write(b); t = subprocess.run(['@SDK@/cell/host-win32/spu/bin/spu-lv2-objdump.exe', '-D', '-z', '-b', 'binary', '-m', 'spu', '--adjust-vma=0x4000', O + n + '.bin'], capture_output=True, text=True, encoding='latin1').stdout; k = 0
    with open(O + n + '.s', 'w', newline='\n') as f:
        for l in t.split('\n'):
            q = l.rstrip().split('\t')
            if len(q) < 3 or not re.match(r'^ *[0-9a-f]+:$', q[0]): continue
            x = ' '.join(q[2:]); x = re.sub(r'<[^>]*>', '', x); x = re.sub(r' +', ' ', x).strip(); m = re.match(r'^(br|bra|brsl|brasl|brz|brnz|brhz|brhnz|hbrr|hbra|lqr|stqr|lqa|stqa)\b(.*?)([0-9a-f]+)( #.*)?$', x)
            f.write('%s: %s\n' % (q[0].strip().rstrip(':'), x)); k += 1
    print(n, len(b), k, 'lines')
