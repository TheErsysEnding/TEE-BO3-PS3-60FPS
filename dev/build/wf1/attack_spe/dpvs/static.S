# the new program of the SPE job r_dpvs_static (17456 bytes, as long as the old one): attack_spe/dpvs/image.bin, made by dpvs/mk.py from the old program and dpvs/cull.c.
# switched by one data word: record of the job module 1cc58b8 + 0xc = address of the program
.text
.balign 128
dp_static: .incbin "@BO3@/build/wf1/attack_spe/dpvs/image.bin"
.balign 128
.space 512
