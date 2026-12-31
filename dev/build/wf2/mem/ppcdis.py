"""dis.py from to [elf]: PPE code of the executable as text"""
import sys, struct
from capstone import *
a, e = int(sys.argv[1], 16), int(sys.argv[2], 16); b = open(sys.argv[3] if len(sys.argv) > 3 else '@BO3@/build/patch/zm_all10.elf', 'rb').read()[a - 0x10000:e - 0x10000]
md = Cs(CS_ARCH_PPC, CS_MODE_64 | CS_MODE_BIG_ENDIAN); md.skipdata = True
for i in md.disasm(b, a): print('%06x %s %-10s %s' % (i.address, bytes(i.bytes).hex(), i.mnemonic, i.op_str))
