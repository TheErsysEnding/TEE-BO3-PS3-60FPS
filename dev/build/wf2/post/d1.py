"""d1.py from to [build]: plain disassembly, one instruction per line, compact (interpreter's elf or a build)"""
import sys, subprocess, os
a, b = int(sys.argv[1], 16), int(sys.argv[2], 16); e = '@BO3@/build/%s.elf' % (sys.argv[3] if len(sys.argv) > 3 else 'bo3zm19s')
r = subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe', '-d', '--start-address=%#x' % a, '--stop-address=%#x' % b, e], capture_output=True, text=True).stdout
for l in r.split('\n'):
    q = l.split('\t')
    if len(q) >= 3: print(q[0].strip(), ' '.join(q[2:]).replace(' ', ' ', 1))
