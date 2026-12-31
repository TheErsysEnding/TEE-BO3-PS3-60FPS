import sys, struct, re; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src']
import fpdis
L = open('@BO3@/build/wf2/attack_rep/glow1/glow.S').read(); w = [int(x, 16) for x in re.findall(r'0x([0-9a-f]{8})', L.split('glow_prog:')[1])]; b = struct.pack('>%dI' % len(w), *w)
for n, a, e in (('SQU', 0, 256), ('CCU', 256, len(b))):
    print('==', n, e - a, 'bytes')
    for x in fpdis.dec(b[a:e] + bytes(32), 60)[0]: print('  ', x)
print(len(w), 'words')
bin_ = open('@BO3@/build/wf2/attack_rep/glow1/final/glow.bin', 'rb').read(); print('program bytes in the final binary equal:', bin_[0x30:0x30 + len(b)] == b, 'final = tested binary:', bin_ == open('@BO3@/build/wf2/attack_rep/glow1/glow.bin', 'rb').read())
