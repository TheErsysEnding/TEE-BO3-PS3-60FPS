"""ppe.py from to [elf]: disassembly of the main program (addresses in hex)"""
import subprocess, struct, re, sys
E = open('@BO3@/build/%s.elf' % (sys.argv[3] if len(sys.argv) > 3 else 'bo3zmt33s'), 'rb').read(); S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(5)]
def rd(a, n):
    for t, fl, o, v, p, fs, ms, al in S:
        if t == 1 and v <= a < v + fs: return E[o + a - v:o + a - v + n]
def dis(a, b):
    open('@BO3@/build/wf2/models/v2/run/ppe.bin', 'wb').write(rd(a, b - a)); t = subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe', '-D', '-b', 'binary', '-m', 'powerpc:common64', '-EB', '--adjust-vma=%#x' % a, '@BO3@/build/wf2/models/v2/run/ppe.bin'], capture_output=True, text=True).stdout
    return [re.sub(r'\t(?:[0-9a-f]{2} ){4}\t', '  ', l) for l in t.splitlines() if re.match(r'\s+[0-9a-f]+:', l)]
if __name__ == '__main__': print('\n'.join(dis(int(sys.argv[1], 16), int(sys.argv[2], 16))))
